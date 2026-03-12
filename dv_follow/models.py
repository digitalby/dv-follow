from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Case:
    confirmation_number: str
    last_name: str
    year_of_birth: int
    label: str = ""


@dataclass
class StatusResult:
    case: Case
    status_text: str
    selected: bool
    timestamp: datetime = field(default_factory=datetime.now)
    screenshot_path: str | None = None
