"""Adds or replaces one pack in catalog.json from its staged release assets.

    python3 -I Scripts/catalog.py ID VERSION [STAGED_DIR]

Every size and SHA-256 is computed from the staged files: each .gz is inflated the way the app
inflates it (zlib, gzip framing), and the database must match the manifest's databaseSHA256.
The pack's release tag is ID-VERSION. Upload the assets to that release before pushing the
catalog, since the app reads catalog.json from main.
"""
import hashlib, json, os, sys, zlib

BASE = "https://github.com/neoanki2/vocabulary-packs/releases/download"
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pack_id, version = sys.argv[1], sys.argv[2]
staged = sys.argv[3] if len(sys.argv) > 3 else os.path.join(root, "staged")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return os.stat(path).st_size, h.hexdigest()


def inflated(path):
    h, size, d = hashlib.sha256(), 0, zlib.decompressobj(16 + zlib.MAX_WBITS)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            out = d.decompress(chunk)
            h.update(out)
            size += len(out)
    out = d.flush()
    h.update(out)
    size += len(out)
    if not d.eof or d.unused_data:
        sys.exit(f"{path} is not a single complete gzip stream")
    return size, h.hexdigest()


asset = lambda suffix: os.path.join(staged, pack_id + suffix)
tag = f"{pack_id}-{version}"
url = lambda suffix: f"{BASE}/{tag}/{pack_id}{suffix}"
manifest = json.load(open(asset(".manifest.json"), encoding="utf-8"))
metadata = json.load(open(asset(".metadata.json"), encoding="utf-8"))
if manifest["id"] != pack_id or metadata["id"] != pack_id:
    sys.exit("The staged manifest or metadata names another pack.")
if manifest.get("mediaFiles"):
    sys.exit("Packs with media files need their media listed as files; add that before publishing one.")

database_size, database_sha = inflated(asset(".lexicon.sqlite.gz"))
if database_sha != manifest["databaseSHA256"]:
    sys.exit("The staged database does not match the manifest's databaseSHA256.")
manifest_size, manifest_sha = digest(asset(".manifest.json"))
lexicon_size, lexicon_sha = digest(asset(".lexicon.sqlite.gz"))
text_size, text_sha = inflated(asset(".jsonl.gz"))
text_gz_size, text_gz_sha = digest(asset(".jsonl.gz"))
metadata_size, metadata_sha = digest(asset(".metadata.json"))

provenance = manifest.get("provenance") or {}
entry = {
    "id": pack_id,
    "title": manifest["title"],
    "summary": manifest.get("summary", ""),
    "targetLanguage": manifest.get("targetLanguage"),
    "hostLanguage": manifest.get("hostLanguage"),
    "languages": manifest["languages"],
    "capabilities": sorted(manifest["capabilities"]),
    "packFormatVersion": manifest["formatVersion"],
    "version": version,
    "entryCount": manifest["entryCount"],
    "license": provenance.get("license", ""),
    "attribution": provenance.get("attribution", ""),
}
if provenance.get("sourceURL"):
    entry["sourceURL"] = provenance["sourceURL"]
entry.update({
    "databaseSHA256": manifest["databaseSHA256"],
    "files": [
        {"path": "manifest.json", "url": url(".manifest.json"), "size": manifest_size, "sha256": manifest_sha,
         "compression": "none"},
        {"path": manifest["databaseFile"], "url": url(".lexicon.sqlite.gz"), "size": database_size,
         "sha256": database_sha, "compression": "gzip", "compressedSize": lexicon_size,
         "compressedSHA256": lexicon_sha},
    ],
    "text": {"url": url(".jsonl.gz"), "size": text_size, "sha256": text_sha, "compression": "gzip",
             "compressedSize": text_gz_size, "compressedSHA256": text_gz_sha,
             "metadataURL": url(".metadata.json"), "metadataSize": metadata_size, "metadataSHA256": metadata_sha},
})

path = os.path.join(root, "catalog.json")
catalog = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else \
    {"format": "neoanki-vocabulary-catalog", "formatVersion": 1, "packs": []}
catalog["packs"] = sorted([p for p in catalog["packs"] if p["id"] != pack_id] + [entry], key=lambda p: p["id"])
with open(path, "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)
    f.write("\n")
for suffix in (".manifest.json", ".metadata.json"):
    with open(asset(suffix), "rb") as a, open(os.path.join(root, "packs", pack_id + suffix), "wb") as b:
        b.write(a.read())
print(f"catalog.json: {pack_id} {version}, release tag {tag}")
