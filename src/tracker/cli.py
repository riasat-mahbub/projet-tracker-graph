import argparse
import os
import sys

from tracker.models.schema import VALID_TYPES, VALID_STATUSES, VALID_PRIORITIES, VALID_SEVERITIES, VALID_EFFORTS


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="tracker", description="Project knowledge graph tool")
    parser.add_argument("--tracker-dir", default=None,
                        help="Data directory name (default: tracker; env: TRACKER_DIR)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Scaffold a new tracker/ directory")
    p_init.add_argument("path", nargs="?", default=None, help="Project root (default: cwd)")
    p_init.set_defaults(func=lambda a: _import_and_run("init", a))

    p_new = sub.add_parser("new", help="Create a new entry")
    p_new.add_argument("type", choices=sorted(VALID_TYPES))
    p_new.add_argument("name")
    p_new.add_argument("--summary")
    p_new.add_argument("--status", default="PROPOSED", choices=sorted(VALID_STATUSES))
    p_new.add_argument("--tags", default="")
    p_new.add_argument("--priority", choices=sorted(VALID_PRIORITIES))
    p_new.add_argument("--severity", choices=sorted(VALID_SEVERITIES))
    p_new.add_argument("--effort", choices=sorted(VALID_EFFORTS))
    p_new.add_argument("--owner")
    p_new.add_argument("--description")
    p_new.set_defaults(func=lambda a: _import_and_run("new", a))

    p_close = sub.add_parser("close", help="Mark an entry DONE")
    p_close.add_argument("id", help="Entry ID (e.g. BUG-001)")
    p_close.add_argument("--resolution", default="")
    p_close.set_defaults(func=lambda a: _import_and_run("close", a))

    p_val = sub.add_parser("validate", help="Check all entries against schema")
    p_val.set_defaults(func=lambda a: _import_and_run("validate", a))

    p_rebuild = sub.add_parser("rebuild", help="Regenerate indexes, graph.json, and backlinks")
    p_rebuild.set_defaults(func=lambda a: _import_and_run("rebuild", a))

    p_migrate = sub.add_parser("migrate", help="Upgrade entries from older schema versions")
    p_migrate.set_defaults(func=lambda a: _import_and_run("migrate", a))

    p_doctor = sub.add_parser("doctor", help="Validate and auto-fix common issues")
    p_doctor.set_defaults(func=lambda a: _import_and_run("doctor", a))

    p_search = sub.add_parser("search", help="Full-text and field search")
    p_search.add_argument("query")
    p_search.set_defaults(func=lambda a: _import_and_run("search", a))

    p_affects = sub.add_parser("affects", help="Find entries that affect a file path")
    p_affects.add_argument("path", help="File path to look up (exact match)")
    p_affects.set_defaults(func=lambda a: _import_and_run("affects", a))

    p_stats = sub.add_parser("stats", help="Aggregated entry counts")
    p_stats.set_defaults(func=lambda a: _import_and_run("stats", a))

    args = parser.parse_args(argv)
    if args.tracker_dir:
        os.environ["TRACKER_DIR"] = args.tracker_dir
    args.func(args)


def _import_and_run(cmd: str, args: argparse.Namespace) -> None:
    import importlib
    module = importlib.import_module(f"tracker.commands.{cmd}")
    getattr(module, f"cmd_{cmd}")(args)


if __name__ == "__main__":
    main()
