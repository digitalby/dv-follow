from pathlib import Path

import yaml

from .models import Case

DEFAULT_CONFIG_DIR = Path.home() / ".dv-follow"
DEFAULT_CONFIG_PATH = DEFAULT_CONFIG_DIR / "config.yaml"


def load_config(path: Path | None = None) -> dict:
    path = path or DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Config not found at {path}. "
            f"Copy config.example.yaml to {DEFAULT_CONFIG_PATH} and edit it."
        )
    with open(path) as f:
        cfg = yaml.safe_load(f)

    # Resolve ~ in paths
    for key in ("storage_path", "screenshots_dir"):
        if key in cfg:
            cfg[key] = str(Path(cfg[key]).expanduser())

    return cfg


def get_cases(cfg: dict) -> list[Case]:
    cases = []
    for entry in cfg.get("cases", []):
        cases.append(
            Case(
                confirmation_number=entry["confirmation_number"],
                last_name=entry["last_name"],
                year_of_birth=int(entry["year_of_birth"]),
                label=entry.get("label", ""),
            )
        )
    return cases
