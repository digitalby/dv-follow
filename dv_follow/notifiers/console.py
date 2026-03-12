from . import Notifier
from ..models import StatusResult


class ConsoleNotifier(Notifier):
    def notify(self, result: StatusResult, changed: bool) -> None:
        label = result.case.label or result.case.confirmation_number
        marker = "CHANGED!" if changed else "no change"
        selected = "SELECTED" if result.selected else "Not selected"
        print(f"\n[{label}] ({marker}) — {selected}")
        print(f"  Status: {result.status_text[:120]}")
        if result.screenshot_path:
            print(f"  Screenshot: {result.screenshot_path}")
