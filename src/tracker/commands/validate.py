from tracker._utils import find_tracker_root
from tracker.services.validator import TrackerValidator


def cmd_validate(args) -> None:
    root = find_tracker_root()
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
