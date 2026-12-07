#!/usr/bin/env python3
"""Print the tag and commit of the proton-bridge git source in the manifest.

Usage: manifest_info.py [--field tag|commit] [--allow-missing] [manifest]

Without --field, prints tag= and commit= lines for $GITHUB_OUTPUT.
With --allow-missing, a manifest without the source prints nothing.
"""

import argparse
import re
import sys

import yaml

MANIFEST = "ch.protonmail.protonmail-bridge.yaml"
URL = "https://github.com/ProtonMail/proton-bridge"
FORMATS = {
    "tag": re.compile(r"v\d+\.\d+\.\d+"),
    "commit": re.compile(r"[0-9a-f]{40}"),
}


def bridge_source(path):
    with open(path) as f:
        manifest = yaml.safe_load(f)
    for module in manifest["modules"]:
        if not isinstance(module, dict):
            continue
        for source in module.get("sources", []):
            if isinstance(source, dict) and source.get("url") == URL:
                return source
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--field", choices=FORMATS)
    parser.add_argument("--allow-missing", action="store_true")
    parser.add_argument("manifest", nargs="?", default=MANIFEST)
    args = parser.parse_args()

    source = bridge_source(args.manifest)
    if source is None:
        if args.allow_missing:
            return
        sys.exit(f"no {URL} source in {args.manifest}")

    values = {}
    for field, pattern in FORMATS.items():
        value = str(source.get(field, ""))
        if not pattern.fullmatch(value):
            sys.exit(f"unexpected {field} in {args.manifest}: {value!r}")
        values[field] = value

    if args.field:
        print(values[args.field])
    else:
        for field, value in values.items():
            print(f"{field}={value}")


if __name__ == "__main__":
    main()
