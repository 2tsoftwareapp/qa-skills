#!/usr/bin/env python3
"""Download one third-party writing skill into <qa>/shared/writing-skills/. Run only after the tester agreed.

Only Markdown and the licence are taken, from a fixed commit, and each file must match its recorded checksum.
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

VERSION = "2.10.0"
RAW = "https://raw.githubusercontent.com/{repo}/{commit}/{path}"
# To update an entry: read the new files first, then change the commit and the checksums together.
CATALOG = {
    "humanizer": {
        "repo": "blader/humanizer",
        "commit": "4440bf266fc1958ed52729e830c0c9139f6dbfc3",
        "note": "English; rules come with exceptions; about 23 KB",
        "files": {
            "SKILL.md": "9810c9786a8f326ea6808ff0340b5df9136aa4e22743483ee15291aed8cafbe6",
            "LICENSE": "4ac4810254ab36d45419141aeb8e69bf50652cfafe5b2dab947d06d44e5cbf96",
        },
    },
    "stop-slop": {
        "repo": "hardikpandya/stop-slop",
        "commit": "8da1f030185bdfe8471220585162991eaeb970e9",
        "note": "English; short and strict; about 13 KB",
        "files": {
            "SKILL.md": "7432a1d9ebdd42b27666da8458af252edf549f723fb14bcd4791425103930310",
            "LICENSE": "2e2b2beaf41cc0ce28485455a62aed81777cdcdf68702e142427aef1cd720f2c",
            "references/examples.md": "49c592899eb4457f95d0767e15e3143569e2cef50f2927c3174e62432984cd3d",
            "references/phrases.md": "4ca1b7e97123b5c67eff3dc97e5e977332e0b24021265c1553888a93ec33fa93",
            "references/structures.md": "ffbf1316c7fb5aaf552de005609a64a9639b546ecd76bfb0e482864d5bbe6f58",
        },
    },
    "avoid-ai-writing": {
        "repo": "conorbronsdon/avoid-ai-writing",
        "commit": "48cd2aa4a556f3d28b497bc25f3b7a5579e7abe4",
        "note": "English; detect-only mode; about 220 KB, costly to read on every document",
        "files": {
            "SKILL.md": "29eb25a7692a1771f1e8a725061df549b6ce6f5c22953ac4be27a19652a58081",
            "LICENSE": "4da9b9f0bb899269b6e79fb383b4c3f24ebcadf7352f970871bae3e215401589",
            "references/patterns.md": "03a66aacf461a60fe89812018f73b747245706298d407a66f6af1cff926e5d71",
        },
    },
}


def download(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def install(name, root, folder="qa", fetch=download, catalog=CATALOG):
    if name not in catalog:
        raise ValueError(f"unknown writing skill '{name}', choose from {', '.join(catalog)}")
    root = root.resolve()
    target = (root / folder.strip("/") / "shared" / "writing-skills" / name).resolve()
    if not folder.strip("/") or not target.is_relative_to(root):
        raise ValueError("QA folder must be inside the repository")
    where = target.relative_to(root).as_posix()
    if target.exists():
        return {"already": where}
    entry = catalog[name]
    files = {}
    for path, digest in entry["files"].items():
        data = fetch(RAW.format(repo=entry["repo"], commit=entry["commit"], path=path))
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{name}: {path} differs from the reviewed version, nothing was written")
        files[path] = data
    # Written only after every file matched, so a failure leaves no half-installed skill.
    for path, data in files.items():
        out = target / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    return {"installed": where, "source": f"https://github.com/{entry['repo']}/tree/{entry['commit']}"}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("name", nargs="?", help="leave out to list what can be installed")
    ap.add_argument("--root", default=".")
    ap.add_argument("--qa-folder", default="qa")
    a = ap.parse_args()
    if not a.name:
        print(json.dumps({name: {"source": f"https://github.com/{e['repo']}/tree/{e['commit']}", "license": "MIT",
                                 "note": e["note"]} for name, e in CATALOG.items()}, indent=1))
        return
    try:
        print(json.dumps(install(a.name, Path(a.root), a.qa_folder)))
    except (OSError, ValueError) as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
