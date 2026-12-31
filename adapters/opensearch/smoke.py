"""Verify the experimental plugin on a disposable OpenSearch instance."""

import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4


BASE = "http://127.0.0.1:19200"


def request(method, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    with urlopen(Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"}), timeout=15) as response:
        return json.load(response)


def main():
    index = "fidel_plugin_" + uuid4().hex
    filters = {
        "fidel_am": {"type": "fidel_normalization", "language": "am"},
        "fidel_ti": {"type": "fidel_normalization", "language": "ti"},
        "fidel_disabled": {"type": "fidel_normalization", "language": "am", "fold_homophones": False},
    }
    analyzers = {name: {"type": "custom", "tokenizer": "standard", "filter": [name]} for name in filters}
    request("PUT", f"/{index}", {
        "settings": {"analysis": {"filter": filters, "analyzer": analyzers}},
        "mappings": {"properties": {"text": {"type": "text", "analyzer": "fidel_am"}}},
    })
    try:
        text = "ሐብታሙ፡ሠላም English"
        def tokens(analyzer):
            return request("POST", f"/{index}/_analyze", {"analyzer": analyzer, "text": text})["tokens"]
        baseline = tokens("standard")
        folded = tokens("fidel_am")
        assert [item["token"] for item in folded] == ["ሀብታሙ", "ሰላም", "English"]
        assert tokens("fidel_ti") == tokens("fidel_disabled")
        assert [item["token"] for item in tokens("fidel_ti")] == ["ሐብታሙ", "ሠላም", "English"]
        for before, after in zip(baseline, folded):
            assert tuple(before[key] for key in ("start_offset", "end_offset", "position")) == tuple(after[key] for key in ("start_offset", "end_offset", "position"))
        request("PUT", f"/{index}/_doc/1?refresh=true", {"text": "ሐብታሙ"})
        result = request("POST", f"/{index}/_search", {"query": {"match": {"text": "ሀብታሙ"}}})
        assert [hit["_id"] for hit in result["hits"]["hits"]] == ["1"]
    finally:
        request("DELETE", f"/{index}")
    invalid_index = index + "_invalid"
    try:
        request("PUT", f"/{invalid_index}", {"settings": {"analysis": {
            "filter": {"missing_language": {"type": "fidel_normalization"}},
            "analyzer": {"invalid_analyzer": {"type": "custom", "tokenizer": "standard", "filter": ["missing_language"]}},
        }}})
    except HTTPError as error:
        assert error.code == 400
    else:
        request("DELETE", f"/{invalid_index}")
        raise AssertionError("Missing language configuration was accepted")
    print("Plugin normalization, offsets, opt-out, retrieval and validation passed")


if __name__ == "__main__":
    main()
