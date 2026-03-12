from abc import ABC, abstractmethod

from ..models import StatusResult


class Notifier(ABC):
    @abstractmethod
    def notify(self, result: StatusResult, changed: bool) -> None: ...


def build_notifiers(notifier_configs: list[dict]) -> list[Notifier]:
    from .console import ConsoleNotifier
    from .desktop import DesktopNotifier
    from .email import EmailNotifier
    from .telegram import TelegramNotifier

    registry: dict[str, type[Notifier]] = {
        "console": ConsoleNotifier,
        "email": EmailNotifier,
        "telegram": TelegramNotifier,
        "desktop": DesktopNotifier,
    }

    notifiers = []
    for entry in notifier_configs:
        ntype = entry["type"]
        cls = registry.get(ntype)
        if cls is None:
            raise ValueError(f"Unknown notifier type: {ntype}")
        kwargs = {k: v for k, v in entry.items() if k != "type"}
        notifiers.append(cls(**kwargs))
    return notifiers
