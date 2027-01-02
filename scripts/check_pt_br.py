"""Validate the Football Legacy PT-BR catalogue in source and packages."""
import json
import re
import sys
from pathlib import Path

PRINTF = re.compile(r"%[-+#0]*\d*(?:\.\d+)?(?:hh|h|ll|l|z|j|t)?[diouxXeEfgGcsp%]")
FIELD = re.compile(r"\{([^{}]+)\}")


def load(path):
    def unique(pairs):
        mapping = dict(pairs)
        if len(mapping) != len(pairs):
            raise ValueError(f"Duplicate key in {path}")
        return mapping

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def signature(text):
    fields = sorted((field.split("|")[0], field.count("|")) for field in FIELD.findall(text))
    return fields, PRINTF.findall(text), text.count("\n"), text.count("{"), text.count("}")


def main():
    lang = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("assets/lang")
    source, target = (load(lang / f"{name}.json") for name in ("English", "Brazilian"))
    assert source.keys() == target.keys(), "PT-BR key set differs from English"
    for key, original in source.items():
        translated = target[key]
        assert isinstance(translated, str) and translated.strip(), key
        assert signature(original) == signature(translated), f"Format mismatch: {key}"
        assert "\ufffd" not in translated, f"Bad Unicode: {key}"
    print(f"PT-BR: {len(target)} keys, dynamic fields and line breaks verified")


if __name__ == "__main__":
    main()
