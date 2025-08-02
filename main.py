# main.py
import asyncio
import logging
import sys

from assistant import AliceAssistant
from config import settings

async def main():
    """Initializes and runs the Alice Assistant."""
    # Set logging to WARNING to hide INFO messages from the console
    logging.basicConfig(level=logging.WARNING, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Settings are now loaded from the imported instance
    assistant = AliceAssistant(settings)
    
    try:
        await assistant.run_interactive()
    except KeyboardInterrupt:
        print("\nExiting gracefully...")
    except Exception as e:
        logging.critical(f"A critical error occurred: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(main())