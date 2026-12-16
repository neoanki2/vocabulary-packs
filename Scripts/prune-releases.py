"""Deletes every GitHub Release (and its tag) that the published catalog no longer points to.

    python3 -I Scripts/prune-releases.py [--dry-run]

Run it after pushing catalog.json. It keeps every release that catalog.json on main (what the app
reads) or the local catalog.json uses, so neither a live pack nor a release uploaded for an
unpushed catalog is deleted. It stops without deleting anything if a release main's catalog uses
is missing.
"""
import json, os, subprocess, sys

dry_run = "--dry-run" in sys.argv[1:]
BASE = "https://github.com/neoanki2/vocabulary-packs/releases/download/"


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"{' '.join(args[:3])} failed: {result.stderr.strip()}")
    return result.stdout


def tags(catalog):
    found = set()
    for pack in catalog["packs"]:
        urls = [f["url"] for f in pack["files"]] + [pack["text"]["url"], pack["text"]["metadataURL"]]
        for url in urls:
            if not url.startswith(BASE):
                sys.exit(f"{pack['id']} has a file outside this repository's releases: {url}")
            found.add(url[len(BASE):].split("/")[0])
    return found


used = tags(json.loads(run("gh", "api", "-H", "Accept: application/vnd.github.raw",
                           "repos/neoanki2/vocabulary-packs/contents/catalog.json?ref=main")))
local = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "catalog.json")
kept = used | tags(json.load(open(local, encoding="utf-8")))
if not used:
    sys.exit("The published catalog lists no packs; refusing to delete every release.")

releases = set(run("gh", "release", "list", "--limit", "1000", "--json", "tagName", "--jq", ".[].tagName").split())
missing = used - releases
if missing:
    sys.exit(f"The published catalog uses releases that do not exist: {', '.join(sorted(missing))}")

for tag in sorted(releases - kept):
    if dry_run:
        print(f"would delete {tag}")
    else:
        run("gh", "release", "delete", tag, "--yes", "--cleanup-tag")
        print(f"deleted {tag}")
print(f"kept {len(releases & kept)} releases used by the catalog")
