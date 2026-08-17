import argparse
import asyncio
import sys


def _entrypoint(parser: argparse.ArgumentParser, argv: list[str] | None = None) -> None:
    args = argv if argv is not None else sys.argv[1:]
    parsed = parser.parse_args(args)
    if not getattr(parsed, "command", None):
        parser.print_help()
        return
    asyncio.run(parsed.command(parsed))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="TotalChainEcommerceFastAPI")
    subparsers = parser.add_subparsers(dest="command")

    from src.core.cli import check_db, init_database, seed_database

    init_parser = subparsers.add_parser("init-db", help="Create database and tables")
    init_parser.add_argument("--drop", action="store_true", help="Drop existing tables first")
    init_parser.set_defaults(command=init_database)

    seed_parser = subparsers.add_parser("seed", help="Insert seed data")
    seed_parser.add_argument("--skip-users", action="store_true", help="Skip demo users")
    seed_parser.set_defaults(command=seed_database)

    trash_parser = subparsers.add_parser("check-db", help="Run a database connectivity check")
    trash_parser.set_defaults(command=check_db)

    _entrypoint(parser, argv)


if __name__ == "__main__":
    main()