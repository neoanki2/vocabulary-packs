#!/bin/zsh
# Stages one pack for publication: exports it as text, proves the text compiles back into the
# same database, and writes the release assets into staged/.
#
#   Scripts/stage-pack.sh PATH/TO/Pack.neovocab
#
# Writes staged/<id>.manifest.json, <id>.lexicon.sqlite.gz, <id>.jsonl.gz and <id>.metadata.json.
set -euo pipefail
pack=${1:?usage: Scripts/stage-pack.sh PATH/TO/Pack.neovocab}
root=${0:A:h:h}
cd "$root"
swift build -c release --product neoanki-vocab >/dev/null
tool=$(swift build -c release --show-bin-path)/neoanki-vocab
id=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["id"])' "$pack/manifest.json")
database=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["databaseFile"])' "$pack/manifest.json")
out=staged
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$out"
rm -f "$out/$id".*
"$tool" export --pack "$pack" --output "$work/$id.jsonl" --metadata "$out/$id.metadata.json"
"$tool" compile --input "$work/$id.jsonl" --metadata "$out/$id.metadata.json" --output "$work/$id.neovocab"
cmp "$pack/$database" "$work/$id.neovocab/$database"
echo "Round trip: $database is byte-identical."
gzip -9n -c "$work/$id.jsonl" > "$out/$id.jsonl.gz"
gzip -9n -c "$pack/$database" > "$out/$id.lexicon.sqlite.gz"
cp "$pack/manifest.json" "$out/$id.manifest.json"
echo "Staged $id in $out/."
