from pathlib import Path
from tracker.services.doctor import Doctor


def cmd_doctor(args) -> None:
    root = _find_tracker_root(Path.cwd())
    report = Doctor(root).run()
    for fix in report.get("fixes", []):
        print(f"  FIX  {fix}")
    print(f"Applied {report['fixed']} fixes")
    if report.get("unfixable"):
        for u in report["unfixable"]:
            print(f"  UNFIXABLE {u}")


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    raise SystemExit(f"No tracker/ found at or above {start}")
