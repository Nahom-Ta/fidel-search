"""Run the synthetic fixture on disposable Meilisearch and OpenSearch indexes."""

import argparse
import json
import subprocess
import time
from collections import defaultdict
from pathlib import Path
from urllib.request import Request, urlopen
from uuid import uuid4

from fidel_search.benchmark import score, relevance, validate_fixture
from fidel_search.normalization import normalize
from fidel_search.numerals import normalize_numerals


def folding_transform(folded, numerals=False):
    if not folded:
        return lambda text: text
    if numerals:
        return lambda text: normalize_numerals(normalize(text))
    return normalize


def summarize_sources(results):
    """Aggregate occurrence probes without exposing their query or article text."""
    summary = {}
    for mode, rows in results.items():
        groups = defaultdict(lambda: {"queries": 0, "source_found": 0, "source_first": 0, "returned_hits": 0})
        for row in rows:
            source = row.get("source_id")
            if source is None:
                raise ValueError("Source summary requires source IDs on every query")
            group = groups[row["kind"]]
            group["queries"] += 1
            group["source_found"] += source in row["ids"]
            group["source_first"] += row["ids"][:1] == [source]
            group["returned_hits"] += len(row["ids"])
        summary[mode] = dict(groups)
    return summary


def request(base: str, method: str, path: str, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    with urlopen(Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"}), timeout=15) as response:
        body = response.read()
        return json.loads(body) if body else None


def wait_task(base: str, task: dict) -> None:
    for _ in range(100):
        result = request(base, "GET", f"/tasks/{task['taskUid']}")
        if result["status"] == "succeeded":
            return
        if result["status"] in {"failed", "canceled"}:
            raise RuntimeError(result)
        time.sleep(0.2)
    raise TimeoutError("Meilisearch task did not finish")


def evaluate_meili(base, fixture, folded, *, typo_tolerance=True, numerals=False):
    index = "fidel_" + uuid4().hex
    transform = folding_transform(folded, numerals)
    wait_task(base, request(base, "POST", "/indexes", {"uid": index, "primaryKey": "id"}))
    try:
        docs = [{"id": doc["id"], "text": transform(doc["text"])} for doc in fixture["documents"]]
        wait_task(base, request(base, "PUT", f"/indexes/{index}/settings/searchable-attributes", ["text"]))
        if not typo_tolerance:
            wait_task(base, request(base, "PATCH", f"/indexes/{index}/settings/typo-tolerance", {"enabled": False}))
        wait_task(base, request(base, "POST", f"/indexes/{index}/documents", docs))
        for query in fixture["queries"]:
            response = request(base, "POST", f"/indexes/{index}/search", {"q": transform(query["query"]), "limit": 100})
            ids = [hit["id"] for hit in response["hits"]]
            yield dict(query=query["query"], kind=query["kind"], source_id=query.get("source_id"), ids=ids, metrics=score(ids, relevance(query)))
    finally:
        wait_task(base, request(base, "DELETE", f"/indexes/{index}"))


def evaluate_opensearch(base, fixture, folded, *, analyzer="standard", numerals=False):
    index = "fidel_" + uuid4().hex
    transform = folding_transform(folded and analyzer != "fidel", numerals)
    settings = {}
    if analyzer == "icu":
        settings = {"analysis": {"analyzer": {"fidel_icu": {"type": "custom", "tokenizer": "icu_tokenizer", "filter": ["icu_folding"]}}}}
        analyzer = "fidel_icu"
    elif analyzer == "fidel":
        if folded:
            settings = {"analysis": {
                "filter": {"fidel_am": {"type": "fidel_normalization", "language": "am"}},
                "analyzer": {"fidel_am": {"type": "custom", "tokenizer": "standard", "filter": ["lowercase", "fidel_am"]}},
            }}
            analyzer = "fidel_am"
        else:
            analyzer = "standard"
    request(base, "PUT", f"/{index}", {"settings": settings, "mappings": {"properties": {"text": {"type": "text", "analyzer": analyzer}}}})
    try:
        for doc in fixture["documents"]:
            request(base, "PUT", f"/{index}/_doc/{doc['id']}", {"text": transform(doc["text"])})
        request(base, "POST", f"/{index}/_refresh")
        for query in fixture["queries"]:
            response = request(base, "POST", f"/{index}/_search", {"query": {"match_phrase": {"text": transform(query["query"])}}, "size": 100})
            ids = [hit["_id"] for hit in response["hits"]["hits"]]
            yield dict(query=query["query"], kind=query["kind"], source_id=query.get("source_id"), ids=ids, metrics=score(ids, relevance(query)))
    finally:
        request(base, "DELETE", f"/{index}")


def evaluate_postgres(fixture, folded, *, ranked=False, numerals=False, charabia=False):
    transform = folding_transform(folded, numerals)
    config = "public.charabia" if charabia else "simple"
    service = "pg_charabia" if charabia else "postgres"
    def literal(value):
        return "'" + value.replace("'", "''") + "'"

    statements = ["SET standard_conforming_strings = on;", "CREATE TEMP TABLE docs (id text, text text);"]
    for doc in fixture["documents"]:
        statements.append(f"INSERT INTO docs VALUES ({literal(doc['id'])}, {literal(transform(doc['text']))});")
    for query in fixture["queries"]:
        value = literal(transform(query["query"]))
        query = f"plainto_tsquery('{config}', {value})"
        if ranked:
            statements.append(
                "SELECT COALESCE(json_agg(id ORDER BY rank DESC, id), '[]'::json) FROM ("
                f"SELECT id, ts_rank_cd(to_tsvector('{config}', text), {query}) AS rank FROM docs "
                f"WHERE to_tsvector('{config}', text) @@ {query} ORDER BY rank DESC, id LIMIT 100) ranked_docs;"
            )
        else:
            statements.append(f"SELECT COALESCE(json_agg(id ORDER BY id), '[]'::json) FROM docs WHERE to_tsvector('{config}', text) @@ {query};")
    compose = str(Path(__file__).with_name("compose.yml"))
    process = subprocess.run(["docker", "compose", "-f", compose, "exec", "-T", service, "psql", "-U", "postgres", "-d", "fidel_lab", "-X", "-qAt", "-v", "ON_ERROR_STOP=1"],
                             input="\n".join(statements), encoding="utf-8", capture_output=True, check=True)
    rows = process.stdout.splitlines()
    if len(rows) != len(fixture["queries"]):
        raise RuntimeError(f"Expected {len(fixture['queries'])} PostgreSQL results, got {len(rows)}")
    for query, row in zip(fixture["queries"], rows):
        ids = json.loads(row)
        yield dict(query=query["query"], kind=query["kind"], source_id=query.get("source_id"), ids=ids, metrics=score(ids, relevance(query)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=("meili", "opensearch", "postgres"))
    parser.add_argument("--fixture", type=Path, default=Path(__file__).with_name("smoke.json"))
    parser.add_argument("--disable-typo-tolerance", action="store_true", help="Disable Meilisearch's generic typo tolerance for both conditions")
    parser.add_argument("--postgres-rank", action="store_true", help="Rank PostgreSQL matches using its native cover-density ranking")
    parser.add_argument("--postgres-charabia", action="store_true", help="Use the PostgreSQL 18 pg_charabia baseline service")
    parser.add_argument("--opensearch-analyzer", choices=("standard", "icu", "fidel"), default="standard", help="Compare standard, ICU, or the installed experimental Fidel plugin")
    parser.add_argument("--numerals", action="store_true", help="Enable Ethiopic numeral conversion in the folded condition")
    parser.add_argument("--summary", action="store_true", help="Print aggregate source-occurrence counts without query text")
    args = parser.parse_args()
    fixture = validate_fixture(json.loads(args.fixture.read_text(encoding="utf-8")))
    if args.disable_typo_tolerance and args.engine != "meili":
        parser.error("--disable-typo-tolerance requires meili")
    if args.postgres_rank and args.engine != "postgres":
        parser.error("--postgres-rank requires postgres")
    if args.postgres_charabia and args.engine != "postgres":
        parser.error("--postgres-charabia requires postgres")
    if args.opensearch_analyzer != "standard" and args.engine != "opensearch":
        parser.error("--opensearch-analyzer requires opensearch")
    if args.opensearch_analyzer == "fidel" and args.numerals:
        parser.error("The Fidel plugin currently implements letter folding only")
    if args.engine == "postgres":
        results = {mode: list(evaluate_postgres(fixture, folded, ranked=args.postgres_rank, numerals=args.numerals, charabia=args.postgres_charabia)) for mode, folded in (("raw", False), ("folded", True))}
    elif args.engine == "meili":
        results = {mode: list(evaluate_meili("http://127.0.0.1:17700", fixture, folded, typo_tolerance=not args.disable_typo_tolerance, numerals=args.numerals)) for mode, folded in (("raw", False), ("folded", True))}
    else:
        results = {mode: list(evaluate_opensearch("http://127.0.0.1:19200", fixture, folded, analyzer=args.opensearch_analyzer, numerals=args.numerals)) for mode, folded in (("raw", False), ("folded", True))}
    print(json.dumps(summarize_sources(results) if args.summary else results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
