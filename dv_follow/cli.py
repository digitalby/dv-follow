import shutil
from pathlib import Path

import click

from .checker import check_case
from .config import DEFAULT_CONFIG_DIR, DEFAULT_CONFIG_PATH, get_cases, load_config
from .notifiers import build_notifiers
from .storage import Storage


@click.group()
def cli() -> None:
    """DV Lottery status monitor."""


@cli.command()
@click.option("--config", "config_path", type=click.Path(exists=True), default=None)
def check(config_path: str | None) -> None:
    """Check status for all configured cases."""
    cfg = load_config(Path(config_path) if config_path else None)
    cases = get_cases(cfg)
    notifiers = build_notifiers(cfg.get("notifiers", [{"type": "console"}]))
    store = Storage(cfg.get("storage_path", str(DEFAULT_CONFIG_DIR / "history.db")))
    screenshots_dir = cfg.get("screenshots_dir", str(DEFAULT_CONFIG_DIR / "screenshots"))

    try:
        for case in cases:
            label = case.label or case.confirmation_number
            click.echo(f"\nChecking {label}...")
            try:
                result = check_case(case, screenshots_dir)
                changed = store.has_changed(result)
                store.save_result(result)
                for notifier in notifiers:
                    notifier.notify(result, changed)
            except Exception as e:
                click.echo(f"  Error checking {label}: {e}", err=True)
    finally:
        store.close()


@cli.command()
@click.option("--config", "config_path", type=click.Path(exists=True), default=None)
@click.option("--case", "case_label", default=None, help="Label or confirmation number")
def history(config_path: str | None, case_label: str | None) -> None:
    """Show check history."""
    cfg = load_config(Path(config_path) if config_path else None)
    cases = get_cases(cfg)
    store = Storage(cfg.get("storage_path", str(DEFAULT_CONFIG_DIR / "history.db")))

    try:
        for case in cases:
            label = case.label or case.confirmation_number
            if case_label and case_label not in (case.label, case.confirmation_number):
                continue
            records = store.get_history(case.confirmation_number)
            click.echo(f"\n{'=' * 50}")
            click.echo(f"History for {label} ({case.confirmation_number})")
            click.echo(f"{'=' * 50}")
            if not records:
                click.echo("  No checks recorded yet.")
                continue
            for rec in records:
                selected = "SELECTED" if rec["selected"] else "Not selected"
                click.echo(f"  [{rec['checked_at']}] {selected}")
                click.echo(f"    {rec['status_text'][:100]}")
    finally:
        store.close()


@cli.command("config")
@click.option("--init", "do_init", is_flag=True, help="Create default config file")
def config_cmd(do_init: bool) -> None:
    """Show or initialize configuration."""
    if do_init:
        DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        if DEFAULT_CONFIG_PATH.exists():
            click.echo(f"Config already exists at {DEFAULT_CONFIG_PATH}")
            return
        example = Path(__file__).parent.parent / "config.example.yaml"
        if example.exists():
            shutil.copy(example, DEFAULT_CONFIG_PATH)
        else:
            DEFAULT_CONFIG_PATH.write_text(
                "cases:\n"
                '  - label: "My case"\n'
                '    confirmation_number: "2026XXXXXXXXXX"\n'
                '    last_name: "DOE"\n'
                "    year_of_birth: 1990\n\n"
                "notifiers:\n"
                "  - type: console\n\n"
                f"storage_path: {DEFAULT_CONFIG_DIR}/history.db\n"
                f"screenshots_dir: {DEFAULT_CONFIG_DIR}/screenshots\n"
            )
        click.echo(f"Config created at {DEFAULT_CONFIG_PATH}")
        click.echo("Edit it with your case details before running 'dv-follow check'.")
        return

    try:
        cfg = load_config()
        import yaml
        click.echo(yaml.dump(cfg, default_flow_style=False))
    except FileNotFoundError as e:
        click.echo(str(e), err=True)
        click.echo("Run 'dv-follow config --init' to create a default config.")
