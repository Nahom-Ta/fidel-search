"""Command-line entry point for the experimental offline index."""

import argparse
import json
import sqlite3
import sys
from dataclasses import asdict
from pathlib import Path

from .index import SearchIndex


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--language", choices=("am", "ti"), default="am")
    parser.add_argument("--numerals", action="store_true")
    parser.add_argument("--romanized", action="store_true", help="Enable experimental Amharic cross-script search")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="Add JSONL documents with id and text fields")
    add.add_argument("file", type=Path)
    search = commands.add_parser("search", help="Search the local index")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    remove = commands.add_parser("remove", help="Remove a document from this index")
    remove.add_argument("id")
    serve = commands.add_parser("serve", help="Open a read-only local search API and browser interface")
    serve.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    try:
        with SearchIndex(args.db, language=args.language, numerals=args.numerals, romanized=args.romanized, read_only=args.command == "serve") as index:
            if args.command == "add":
                with args.file.open(encoding="utf-8") as source:
                    count = index.add(json.loads(line) for line in source if line.strip())
                print(json.dumps({"indexed": count}))
            elif args.command == "search":
                print(json.dumps([asdict(item) for item in index.search(args.query, limit=args.limit)], ensure_ascii=False, indent=2))
            elif args.command == "remove":
                print(json.dumps({"removed": index.remove(args.id)}))
            else:
                from .server import serve_index
                serve_index(index, args.port)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        parser.exit(1, f"Fidel Search: {error}\n")


if __name__ == "__main__":
    main()
