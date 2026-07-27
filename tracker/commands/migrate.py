from pathlib import Path
from tracker.services.migrator import TrackerMigrator


def cmd_migrate(args) -> None:
    root = _find_tracker_root(Path.cwd())
    report = TrackerMigrator(root).migrate(target_schema=2)
    for w in report.get("warnings", []):
        print(f"  WARN  {w}")
    for e in report.get("errors", []):
        print(f"  ERROR {e}")
    print(f"Migrated {report['migrated']} files — "
          f"{len(report['errors'])} errors, {len(report['warnings'])} warnings")


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    raise SystemExit(f"No tracker/ found at or above {start}")
