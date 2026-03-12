import requests

from . import Notifier
from ..models import StatusResult


class TelegramNotifier(Notifier):
    def __init__(self, bot_token: str, chat_id: str, **_kwargs: object) -> None:
        self.bot_token = bot_token
        self.chat_id = chat_id

    def notify(self, result: StatusResult, changed: bool) -> None:
        if not changed:
            return

        label = result.case.label or result.case.confirmation_number
        selected = "SELECTED" if result.selected else "Not selected"
        text = (
            f"DV Lottery Update: {label}\n"
            f"Status: {selected}\n\n"
            f"{result.status_text[:500]}"
        )

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        requests.post(url, json={"chat_id": self.chat_id, "text": text}, timeout=15)
