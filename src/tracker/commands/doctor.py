from tracker._utils import find_tracker_root
from tracker.services.doctor import Doctor


def cmd_doctor(args) -> None:
    root = find_tracker_root()
    report = Doctor(root).run()
    for fix in report.get("fixes", []):
        print(f"  FIX  {fix}")
    print(f"Applied {report['fixed']} fixes")
    if report.get("unfixable"):
        for u in report["unfixable"]:
            print(f"  UNFIXABLE {u}")
