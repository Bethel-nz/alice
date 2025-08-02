# /Alice/tools/standard.py
import platform
import os
from typing import List
import pypdf
import docx

from reminders import reminder_service

def set_reminder(delay_minutes: int, message: str) -> str:
    """
    Sets a reminder to be displayed after a specified delay.
    Use this to help the user remember something later.
    Arguments: `delay_minutes` (the number of minutes from now), 
    `message` (the reminder text).
    """
    try:
        reminder_service.schedule_reminder(delay_minutes, message)
        return f"OK. I will remind you in {delay_minutes} minutes about: {message}"
    except Exception as e:
        return f"Sorry, I couldn't set the reminder. Error: {str(e)}"

def get_weather(city: str) -> str:
    """Get weather for a city."""
    weather_data = {
        "new york": "Sunny, 72°F",
        "london": "Cloudy, 65°F",
        "tokyo": "Rainy, 68°F",
        "lagos": "Hot and humid, 88°F"
    }
    return weather_data.get(city.lower(), f"Weather data not available for {city}")

def calculate(expression: str) -> str:
    """Calculate a mathematical expression safely."""
    try:
        allowed_chars = set('0123456789+-*/.() ')
        if not all(c in allowed_chars for c in expression):
            return "Invalid characters in expression"
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Calculation error: {str(e)}"

def calculate_total_price(item_prices: List[float], tax_rate: float) -> float:
    """
    Calculates the total price of a list of items including sales tax.
    Use this for any shopping cart or pricing questions.
    Arguments: `item_prices` (a list of numbers, e.g., [10.99, 5.00]),
    `tax_rate` (a float, e.g., 0.08 for 8% tax).
    """
    subtotal = sum(item_prices)
    total = subtotal * (1 + tax_rate)
    return round(total, 2)

def read_file(filepath: str) -> str:
    """
    Reads content from a file (supports .txt, .pdf, .docx).
    You must provide the full path to the file.
    Use `execute_os_task` with `ls` or `dir` to find files first before using this tool.
    """
    try:
        if not os.path.exists(filepath):
            return f"Error: File not found at '{filepath}'"

        _, extension = os.path.splitext(filepath)
        extension = extension.lower()

        if extension == '.txt':
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        elif extension == '.pdf':
            text = ""
            with open(filepath, 'rb') as f:
                reader = pypdf.PdfReader(f)
                if reader.is_encrypted:
                    return "Error: Cannot read encrypted PDF file."
                for page in reader.pages:
                    text += page.extract_text() or ""
            return text if text.strip() else "PDF contained no extractable text."
        elif extension == '.docx':
            doc = docx.Document(filepath)
            full_text = [para.text for para in doc.paragraphs]
            return '\n'.join(full_text)
        else:
            return f"Error: Unsupported file type '{extension}'. Can only read .txt, .pdf, and .docx files."
    except Exception as e:
        return f"Error reading file '{filepath}': {str(e)}"

def write_file(filename: str, content: str) -> str:
    """
    Writes content to a file specified by the 'filename' parameter.
    The 'filename' can be a full path (e.g., 'C:/Users/user/Desktop/file.txt')
    or just a name (e.g., 'file.txt'), in which case it will be saved in the
    current directory. You must provide both the filename and the content.
    """
    try:
        # Resolve the path. If filename is just a name, it will be in CWD.
        filepath = os.path.abspath(filename)
        
        # Ensure the directory exists
        directory = os.path.dirname(filepath)
        os.makedirs(directory, exist_ok=True)
        
        with open(filepath, 'w') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def get_system_info() -> str:
    """Get basic system information."""
    return f"OS: {platform.system()}, Python: {platform.python_version()}, CWD: {os.getcwd()}" 