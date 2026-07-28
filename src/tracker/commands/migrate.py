from tracker._utils import find_tracker_root
from tracker.services.migrator import TrackerMigrator


def cmd_migrate(args) -> None:
    root = find_tracker_root()
    report = TrackerMigrator(root).migrate(target_schema=2)
    for w in report.get("warnings", []):
        print(f"  WARN  {w}")
    for e in report.get("errors", []):
        print(f"  ERROR {e}")
    print(f"Migrated {report['migrated']} files — "
          f"{len(report['errors'])} errors, {len(report['warnings'])} warnings")
