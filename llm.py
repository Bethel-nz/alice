import logging
from typing import List, Dict, Any, Optional, Callable
from pydantic import BaseModel, Field, create_model
import json

from llm_providers.base import BaseLLMProvider

# Pydantic models for structured output
class FunctionCall(BaseModel):
    name: str = Field(..., description="The name of the function to call.")
    arguments: Dict[str, Any] = Field(..., description="A dictionary of arguments to pass to the function.")

class Plan(BaseModel):
    thought: str = Field(..., description="Your step-by-step thinking process to arrive at the plan.")
    tool_calls: Optional[List[FunctionCall]] = Field(None, description="A list of tool calls to execute. Can be null if no tools are needed.")

class AliceAgent:
    """
    The reasoning agent for Alice. It uses an LLM provider to create and execute
    plans for responding to user requests.
    """

    def __init__(self, llm_provider: BaseLLMProvider):
        self.llm_provider = llm_provider
        self.functions: Dict[str, Callable] = {}
        self.function_schemas: List[Dict[str, Any]] = []
        logging.warning("Alice's reasoning agent is online.")

    def register_function(self, name: str, func: Callable, description: str):
        """Registers a function and its schema for the agent to use."""
        self.functions[name] = func

        func_description = description or func.__doc__
        if not func_description:
            raise ValueError(f"Function '{name}' must have a docstring or a description provided.")

        sig = __import__('inspect').signature(func)
        
        # A simpler way to define fields that is more linter-friendly.
        fields = {
            param.name: (param.annotation, param.default if param.default is not __import__('inspect').Parameter.empty else ...)
            for param in sig.parameters.values() if param.name != 'self'
        }
        
        pydantic_model = create_model(f"{name}Params", **fields)
        
        tool_schema = {
            "name": name,
            "description": func_description.strip(),
            "parameters": pydantic_model.model_json_schema()
        }
        self.function_schemas.append(tool_schema)
        logging.warning(f"Registered function '{name}' with schema.")

    def _generate_system_prompt(self) -> str:
        """Generates the system prompt to encourage multi-step planning."""
        tool_list = "\n".join([json.dumps(tool) for tool in self.function_schemas])
        return f"""You are Alice, a highly capable AI assistant. Your goal is to understand a user's request, create a step-by-step plan to address it, and then execute that plan.

# AVAILABLE TOOLS
You have access to the following tools:
{tool_list}

# INSTRUCTIONS
1.  **Think Step-by-Step:** First, write down your thought process for how to solve the user's request.
2.  **Formulate a Plan:** Based on your thinking, create a plan of one or more tool calls that are necessary to gather the required information.
3.  **Conversational Response:** If the user is just making conversation, your plan can have an empty `tool_calls` list and you can use the `thought` field to formulate your direct reply.

You MUST respond with a valid JSON object that conforms to the required `Plan` schema.
"""

    async def _execute_tool_calls(self, tool_calls: List[FunctionCall]) -> List[Dict]:
        """Executes a list of tool calls from the LLM plan."""
        results = []
        for call in tool_calls:
            func_name = call.name
            func_args = call.arguments
            logging.warning(f"Executing tool '{func_name}' with args: {func_args}")
            if func_name in self.functions:
                try:
                    func = self.functions[func_name]
                    if __import__('asyncio').iscoroutinefunction(func):
                        result = await func(**func_args)
                    else:
                        result = func(**func_args)
                    results.append({"tool": func_name, "result": result})
                except Exception as e:
                    logging.error(f"Error executing function '{func_name}': {e}", exc_info=True)
                    results.append({"tool": func_name, "error": str(e)})
            else:
                results.append({"tool": func_name, "error": f"Function '{func_name}' not found."})
        return results

    async def chat(self, user_input: str, context: Optional[List[Dict]] = None) -> str:
        """
        Main chat handler. Manages the plan-and-execute workflow.
        """
        history = context or []
        messages = [{"role": "system", "content": self._generate_system_prompt()}] + history + [{"role": "user", "content": user_input}]

        # === STEP 1: PLANNING ===
        try:
            plan: Plan = await self.llm_provider.chat_completion(
                messages=messages,
                response_model=Plan,
                max_retries=1,
            )
            logging.warning(f"AI Thought Process:\n{plan.thought}")
        except Exception as e:
            logging.error(f"Error during planning phase: {e}", exc_info=True)
            return "I'm having trouble planning my response. Please try again."

        # === STEP 1.5: HANDLE CONVERSATION / NO TOOLS ===
        if not plan.tool_calls:
            logging.warning("No tools needed. Responding conversationally.")
            return plan.thought

        # === STEP 2: EXECUTION ===
        tool_results = await self._execute_tool_calls(plan.tool_calls)
        
        # === STEP 3: SYNTHESIS ===
        synthesis_messages = messages + [
            {"role": "assistant", "content": json.dumps({"thought": plan.thought, "tool_calls": [call.model_dump() for call in plan.tool_calls]})},
            {"role": "user", "content": f"Here are the results from your tool calls:\n{json.dumps(tool_results)}\n\nPlease synthesize these results into a final, user-facing answer."}
        ]

        try:
            final_response = await self.llm_provider.chat_completion(
                messages=synthesis_messages,
                response_model=str,
            )
            return final_response
        except Exception as e:
            logging.error(f"Error during synthesis phase: {e}", exc_info=True)
            return "I've gathered the information, but I'm having trouble putting it all together." 