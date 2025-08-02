import asyncio
import logging
import sys
from typing import List, Dict
import os
import platform

# Import rich for styling
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# Import prompt_toolkit for advanced CLI features
from prompt_toolkit import PromptSession
from prompt_toolkit.formatted_text import FormattedText

from llm import AliceAgent
from llm_providers.ollama import OllamaProvider
from speech import SpeechService
from tools import standard
from tools.web import WebSearcher
from tools.open_interpreter import OpenInterpreterTool
from config import Settings, settings
from reminders import reminder_service # Import to initialize

class AliceAssistant:
    """The main assistant class that orchestrates all components."""

    def __init__(self, settings: Settings):
        self.settings = settings
        
        # 1. Create the LLM Provider
        # Hardcoding OllamaProvider as it's the only one now.
        llm_provider = OllamaProvider(settings)
        logging.warning("Using Ollama LLM Provider.")
        
        # 2. Create the Agent and pass it the provider
        self.agent = AliceAgent(llm_provider)
        
        self.speech = SpeechService(
            lang_code=settings.TTS_LANG_CODE,
            voice=settings.TTS_VOICE,
            enabled=settings.ENABLE_TTS
        )
        self.conversation_history: List[Dict] = []

        # Instantiate tools
        self.open_interpreter = OpenInterpreterTool(
            model=self.settings.MODEL_NAME,
            base_url=self.settings.OLLAMA_BASE_URL,
            api_key=self.settings.OLLAMA_API_KEY,
            auto_run=self.settings.INTERPRETER_AUTO_RUN
        )
        self.web_searcher = WebSearcher()
        
        self._register_tools()

    async def initialize(self):
        """Warms up the assistant (if needed in the future)."""
        # Warm-up logic can be added here if a provider needs it.
        pass

    def _register_tools(self):
        """Registers all available tools with the agent."""
        # A dictionary mapping function names to their callable and a description.
        tools_to_register = {
            "set_reminder": (standard.set_reminder, "Sets a reminder for the user."),
            "get_weather": (standard.get_weather, "Gets the current weather for a specified city."),
            "calculate": (standard.calculate, "Calculates a mathematical expression."),
            "calculate_total_price": (standard.calculate_total_price, "Calculates the total price of items including tax."),
            "write_file": (standard.write_file, "Writes content to a file."),
            "read_file": (standard.read_file, "Reads content from a file."),
            "get_system_info": (standard.get_system_info, "Gets basic information about the operating system."),
            "execute_os_task": (self.open_interpreter.execute, "Executes a shell command on the local OS."),
            "search_web": (self.web_searcher.get_summary, "Searches the web for a query and returns a summary."),
        }
        
        for name, (func, description) in tools_to_register.items():
            self.agent.register_function(name, func, description)

    def _add_to_history(self, role: str, content: str):
        """Adds a message to the conversation history and enforces context limit."""
        self.conversation_history.append({"role": role, "content": content})
        
        # Keep history to a manageable size
        if len(self.conversation_history) > self.settings.MAX_CONTEXT_MESSAGES * 2:
            # Keep the last N interactions (user + assistant)
            self.conversation_history = self.conversation_history[-(self.settings.MAX_CONTEXT_MESSAGES * 2):]

    async def run_interactive(self):
        """Runs the assistant in a styled, interactive command-line loop with multiline input."""
        console = Console()
        
        os.system('cls' if platform.system() == 'Windows' else 'clear')
        
        # Create a prompt session for handling input
        session = PromptSession()
        
        # Display a welcome panel with instructions
        welcome_panel = Panel(
            Text("Hey I'm Alice, Your local Assistant.. Ask me anything!", justify="center"),
            title="[bold blue]Alice is Online[/bold blue]",
            border_style="blue",
            padding=(1, 2),
            subtitle="[dim](Press [bold]Alt+Enter[/bold] to submit, [bold]Ctrl+C[/bold] to quit)[/dim]"
        )
        console.print(welcome_panel)

        while True:
            try:
                # Use the prompt session to get user input with multiline support
                prompt_text = FormattedText([('bold green', 'You: ')])
                user_input = await session.prompt_async(prompt_text, multiline=True)
                
                if not user_input.strip():
                    continue

                self._add_to_history("user", user_input)
                
                with console.status("[bold cyan]Alice is thinking...[/bold cyan]", spinner="dots"):
                    response_text = await self.agent.chat(
                        user_input=user_input, 
                        context=self.conversation_history
                    )
                
                self._add_to_history("assistant", response_text)
                
                console.print(Text("Alice: ", style="bold blue"), end="")
                console.print(response_text)
                
                self.speech.speak(response_text)

            except (EOFError, KeyboardInterrupt):
                break
        
        console.print("\n[bold red]Alice is offline.[/bold red]")

    async def run_single_query(self, query: str):
        """Run the assistant for a single query."""
        response = await self.agent.chat(query)
        print(response)
        self.speech.speak(response)

async def main():
    """The main entry point for the assistant."""
    reminder_service.start()
    assistant = AliceAssistant(settings)
    
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        await assistant.run_single_query(query)
    else:
        await assistant.run_interactive()

if __name__ == "__main__":
    asyncio.run(main()) 