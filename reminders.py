import asyncio
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

class ReminderService:
    """Manages scheduling and triggering reminders."""
    _instance = None
    _scheduler: AsyncIOScheduler
    _is_running = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(ReminderService, cls).__new__(cls)
            # Create the scheduler but don't start it.
            cls._scheduler = AsyncIOScheduler(timezone="UTC")
        return cls._instance

    def start(self):
        """Starts the scheduler if it's not already running."""
        if self._scheduler and not self._is_running:
            self._scheduler.start()
            self._is_running = True
            print("Reminder service started.")

    def schedule_reminder(self, delay_minutes: int, message: str):
        """Schedules a reminder to be displayed after a delay."""
        if not self._is_running:
            print("Warning: Reminder service is not running. Cannot set reminder.")
            return

        run_time = datetime.utcnow() + timedelta(minutes=delay_minutes)
        self._scheduler.add_job(
            self._display_reminder,
            'date',
            run_date=run_time,
            args=[message]
        )
        print(f"Reminder set for {delay_minutes} minutes from now.")

    @staticmethod
    def _display_reminder(message: str):
        """The actual function that gets called by the scheduler."""
        console = Console()
        panel = Panel(
            Text(message, justify="center"),
            title="[bold magenta]Reminder![/bold magenta]",
            border_style="magenta",
            padding=(1, 2)
        )
        console.print(panel)

# Singleton instance
reminder_service = ReminderService() 