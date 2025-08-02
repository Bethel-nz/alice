# Alice - A Local AI Voice Assistant

Alice is a highly capable, local-first AI assistant that runs on your machine. She is designed to be a flexible and powerful companion for a variety of tasks, from simple conversation to complex, multi-step operations that require tool use.

## ✨ Features

- **Local First:** Runs on your personal machine using **Ollama**, keeping your data private.
- **Voice Interaction:** Provides audible responses using a text-to-speech engine for a more natural interaction.
- **Intelligent Tool Use:** Can leverage tools to interact with the outside world:
  - **Web Search:** Can search the web to answer questions about current events or find up-to-date information.
  - **OS Execution:** Can run shell commands to perform tasks on your local operating system through Open Interpreter.
  - **Standard Tools:** Includes basic tools for calculations, file I/O, and getting system information.
- **Multi-Step Planning:** For complex queries, Alice can formulate a chain of tool calls, execute them, and synthesize the results into a single, comprehensive answer.
- **Advanced CLI:** Features a user-friendly command-line interface powered by `prompt_toolkit` that supports multiline input, which is perfect for pasting code or long questions.

## 🛠️ Tech Stack

- **Core Logic:** Python 3.10+
- **LLM Engine:** Ollama
- **Structured Output:** `instructor`
- **CLI:** `rich` and `prompt_toolkit`
- **Speech:** `TTS` (Coqui TTS)
- **Web Search:** `ddgs`

## 🚀 Getting Started

### Prerequisites

1.  **Ollama:** You must have [Ollama](https://ollama.com/) installed and running.
2.  **LLM Model:** Pull a model for Alice to use. A smaller, instruction-tuned model is recommended for good performance.
    ```bash
    ollama pull llama3.2:3b
    ```
3.  **Python:** Ensure you have Python 3.10 or newer installed.

### Installation

1.  **Clone the Repository:**

    ```bash
    git clone Bethel-nz/alice
    cd alice
    ```

2.  **Create a Virtual Environment:**

    ```bash
    # For Windows
    python -m venv .venv
    .\.venv\Scripts\activate

    # For macOS/Linux
    python -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install Dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Alice:**
    - Rename `config.py.example` to `config.py` (if it exists) or edit `config.py` directly.
    - Set the `MODEL_NAME` to the Ollama model you pulled (e.g., `'llama3.2:3b'`).
    - Adjust any other settings like `ENABLE_TTS` as needed.

### Usage

Run the assistant from your terminal:

```bash
python main.py
```

- Type or paste your message.
- Press **Alt+Enter** (or **Esc+Enter**) to submit a multiline message.
- Press **Ctrl+C** to exit.
