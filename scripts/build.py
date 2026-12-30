"""Build plain and classical rule sets using only the standard library."""

import json
import re
from ipaddress import ip_network
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def text_lines(text):
    for line in text.splitlines():
        value = line.partition("#")[0].strip()
        if value:
            yield value


def openai_prefixes_json(text):
    for item in json.loads(text)["prefixes"]:
        prefixes = [item[k] for k in ("ipv4Prefix", "ipv6Prefix") if k in item]
        if not prefixes:
            raise ValueError("missing IPv4 or IPv6 prefix")
        yield from prefixes


PARSERS = {"openai_prefixes_json": openai_prefixes_json, "text_lines": text_lines}


def domain(value):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*", value):
        raise ValueError(f"expected a bare domain: {value!r}")
    return value.lower()


def render(source, text, manual=""):
    parse = PARSERS[source["parser"]]
    normalize = {"ipcidr": ip_network, "domain": domain}[source["behavior"]]
    entries = {normalize(value) for value in parse(text)}
    minimum = source.get("min_entries", 1)
    if len(entries) < minimum:
        raise ValueError(f"only {len(entries)} unique upstream entries, expected >= {minimum}")

    entries.update(normalize(value) for value in text_lines(manual))
    if source["behavior"] == "ipcidr":
        ordered = sorted(entries, key=lambda net: (net.version, net))
        classical = [f"IP-CIDR{'6' if net.version == 6 else ''},{net},no-resolve"
                     for net in ordered]
    else:
        ordered = sorted(entries)
        classical = [f"DOMAIN,{name}" for name in ordered]
    return "\n".join(map(str, ordered)) + "\n", "\n".join(classical) + "\n"


def build(root=ROOT):
    sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
    outputs = {}
    for name, source in sources.items():
        with urlopen(source["url"], timeout=30) as response:
            text = response.read().decode("utf-8-sig")
        path = root / "manual" / f"{name}.txt"
        manual = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
        plain, classical = render(source, text, manual)
        outputs[f"{name}.list"] = plain
        outputs[f"{name}-classical.list"] = classical
        print(f"{name}: {len(plain.splitlines())} entries")

    # Validate every source before replacing any file.
    rules = root / "rules"
    rules.mkdir(exist_ok=True)
    for filename, content in outputs.items():
        target = rules / filename
        data = content.encode("utf-8")
        if target.exists() and target.read_bytes() == data:
            continue
        with NamedTemporaryFile(dir=rules, delete=False) as tmp:
            tmp.write(data)
        Path(tmp.name).replace(target)


if __name__ == "__main__":
    build()
