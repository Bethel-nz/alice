# /Alice/tools/open_interpreter.py
import interpreter
import logging
import platform

class OpenInterpreterTool:
    def __init__(self, model: str, base_url: str, api_key: str, auto_run: bool):
        self.interpreter = interpreter
        self.interpreter.model = model
        self.interpreter.api_base = str(base_url)
        self.interpreter.api_key = api_key
        self.interpreter.auto_run = auto_run # Critical safety setting
        self.interpreter.llm_supports_functions = False
        
        # OS-aware System Prompt
        os_name = platform.system()
        if os_name == "Windows":
            self.interpreter.system_message = self._get_windows_system_message()
        else: # For Linux, Darwin (macOS), etc.
            self.interpreter.system_message = self._get_unix_system_message()

        if auto_run:
            logging.warning("SECURITY WARNING: Open Interpreter auto_run is enabled.")

    def _get_windows_system_message(self) -> str:
        return (
            "You are an expert AI assistant executing commands on a WINDOWS machine using cmd.exe.\n"
            "Key instructions for Windows:\n"
            "- The user's home directory is `%USERPROFILE%`. The `~` symbol will NOT work.\n"
            "- To create a directory: `mkdir \"%USERPROFILE%\\Desktop\\new_folder\"`\n"
            "- To delete a directory and its contents without confirmation, use `rmdir /s /q \"path\\to\\folder\"`. The `/q` is essential.\n"
            "- To list files, use `dir \"path\\to\\folder\"`.\n"
            "- ALWAYS use double quotes for paths to handle spaces correctly.\n"
            "- Do not ask for clarification or confirmation. Execute the task directly.\n"
            "- When you are done, provide a concise summary of what you did and the result."
        )

    def _get_unix_system_message(self) -> str:
        return (
            "You are an expert AI assistant executing commands on a UNIX-like machine (Linux/macOS).\n"
            "Key instructions for Unix:\n"
            "- The user's home directory is `~`.\n"
            "- To create a directory: `mkdir -p \"~/Desktop/new_folder\"`\n"
            "- To delete a directory and its contents without confirmation, use `rm -rf \"path/to/folder\"`.\n"
            "- To list files, use `ls -la \"path/to/folder\"`.\n"
            "- ALWAYS use double quotes for paths.\n"
            "- Do not ask for clarification or confirmation. Execute the task directly.\n"
            "- When you are done, provide a concise summary of what you did and the result."
        )

    def execute(self, task: str) -> str:
        """
        Executes a task on the OS using Open Interpreter for shell commands, scripts, etc.
        Example: "List files in the current directory."
        """
        self.interpreter.messages.clear()
        try:
            messages = self.interpreter.chat(task, display=False)
            # The last message is typically the summary.
            return messages[-1].get('message', 'Task completed with no message.')
        except Exception as e:
            logging.error(f"Open Interpreter execution failed: {e}")
            return f"An error occurred: {e}" 