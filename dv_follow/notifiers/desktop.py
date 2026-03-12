import subprocess

from . import Notifier
from ..models import StatusResult


class DesktopNotifier(Notifier):
    def notify(self, result: StatusResult, changed: bool) -> None:
        if not changed:
            return

        label = result.case.label or result.case.confirmation_number
        selected = "SELECTED" if result.selected else "Not selected"
        title = f"DV Lottery: {label}"
        message = f"{selected} — {result.status_text[:100]}"

        subprocess.run(
            [
                "osascript",
                "-e",
                f'display notification "{message}" with title "{title}"',
            ],
            check=False,
        )
