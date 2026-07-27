from pathlib import Path
from tracker.services.validator import TrackerValidator


def cmd_validate(args) -> None:
    root = _find_tracker_root(Path.cwd())
    report = TrackerValidator(root).validate()
    if report["errors"]:
        for e in report["errors"]:
            print(f"  ERROR  {e.get('path', '?')}  {e['field']}: {e['issue']}")
    if report["warnings"]:
        for w in report["warnings"]:
            print(f"  WARN   {w.get('path', '?')}  {w['field']}: {w['issue']}")
    print(f"Validated {report['total_entries']} entries — "
          f"{len(report['errors'])} errors, {len(report['warnings'])} warnings")
    if not report["valid"]:
        raise SystemExit(1)


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    raise SystemExit(f"No tracker/ found at or above {start}")
