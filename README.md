# NeoAnki2 vocabulary packs

Ready-made dictionary packs for [NeoAnki2](https://github.com/neoanki2/neoanki2). Each pack
comes in two forms:

- **Binary**: the compiled `.neovocab` pack the app installs. That is a `manifest.json` plus
  `lexicon.sqlite`, published gzip-compressed.
- **Plain text**: the same entries as JSONL, one entry per line, plus a metadata JSON file.
  This is the input `neoanki-vocab compile` reads.

Either form converts to the other with the `neoanki-vocab` tool in this repository. Compiling
a pack's text gives back the published database byte for byte.

## Download in the app

On Mac, iPhone or iPad, open **Vocabulary Packs** and choose **Download Packs…**. The app reads
[`catalog.json`](catalog.json) from this repository's `main` branch. It downloads the pack's
release assets over HTTPS and checks every file's size and SHA-256. Then it installs the pack
the same way as a pack imported from a file.

## Packs

| Pack | ID | Language → meanings | Entries | Version | Binary download | Text download |
|---|---|---|---:|---|---:|---:|
| NeoAnki German–English Dictionary | `neoanki.dictionary.de-en` | German → English | 155,975 | 2026.12.16.1 | 96 MB (133 MB installed) | 68 MB |
| NeoAnki English Dictionary | `neoanki.dictionary.en-en` | English → English | 763,075 | 2026.12.16 | 318 MB (405 MB installed) | 212 MB |
| NeoAnki English–Ukrainian Dictionary | `neoanki.dictionary.en-uk` | English → Ukrainian | 98,570 | 2026.12.16 | 51 MB (64 MB installed) | 40 MB |
| NeoAnki Spanish–English Dictionary | `neoanki.dictionary.es-en` | Spanish → English | 128,527 | 2026.12.16.1 | 76 MB (111 MB installed) | 54 MB |
| NeoAnki French–English Dictionary | `neoanki.dictionary.fr-en` | French → English | 102,844 | 2026.12.16.1 | 50 MB (66 MB installed) | 35 MB |
| NeoAnki Italian–English Dictionary | `neoanki.dictionary.it-en` | Italian → English | 168,554 | 2026.12.16.1 | 82 MB (118 MB installed) | 56 MB |
| NeoAnki Japanese–English Dictionary | `neoanki.dictionary.ja-en` | Japanese → English | 220,668 | 2026.12.16 | 56 MB (80 MB installed) | 39 MB |
| NeoAnki Dutch–English Dictionary | `neoanki.dictionary.nl-en` | Dutch → English | 82,875 | 2026.12.16.1 | 39 MB (49 MB installed) | 27 MB |
| NeoAnki Polish–Ukrainian Dictionary | `neoanki.dictionary.pl-uk` | Polish → Ukrainian | 39,367 | 2026.12.16.1 | 35 MB (53 MB installed) | 25 MB |
| NeoAnki Portuguese–English Dictionary | `neoanki.dictionary.pt-en` | Portuguese → English | 85,162 | 2026.12.16.1 | 54 MB (72 MB installed) | 40 MB |
| NeoAnki Ukrainian Dictionary | `neoanki.dictionary.uk-uk` | Ukrainian → Ukrainian | 197,916 | 2026.12.16 | 246 MB (350 MB installed) | 174 MB |
| NeoAnki Chinese–English Dictionary | `neoanki.dictionary.zh-en` | Chinese → English | 189,133 | 2026.12.16.1 | 141 MB (183 MB installed) | 99 MB |

Each pack version is a GitHub Release tagged `<id>-<version>`. Its assets are:

| Asset | Contents |
|---|---|
| `<id>.manifest.json` | The pack manifest |
| `<id>.lexicon.sqlite.gz` | The pack database, gzip |
| `<id>.jsonl.gz` | Every entry as JSONL, gzip |
| `<id>.metadata.json` | Everything `compile` needs besides the entries |

[`packs/`](packs) keeps each current pack's manifest and metadata under review.

## License

Every pack is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
([full text](CC-BY-SA-4.0.txt)). [NOTICE.md](NOTICE.md) credits the sources each pack is derived from.

## Convert between text and binary

`Scripts/neoanki-vocab` builds and runs NeoAnki2's own pack tool from the `neoanki2` submodule.
The submodule pins the app revision these packs were published with. It needs macOS 14 or
later and Swift 6 (Xcode 16 or later). Clone with the submodule:

```sh
git clone --recursive https://github.com/neoanki2/vocabulary-packs.git
cd vocabulary-packs

# Text → binary
gunzip -k neoanki.dictionary.ja-en.jsonl.gz
Scripts/neoanki-vocab compile --input neoanki.dictionary.ja-en.jsonl \
  --metadata neoanki.dictionary.ja-en.metadata.json --output NeoAnki-Japanese-English.neovocab
Scripts/neoanki-vocab validate --pack NeoAnki-Japanese-English.neovocab

# Binary → text
mkdir Pack.neovocab
gunzip -c neoanki.dictionary.ja-en.lexicon.sqlite.gz > Pack.neovocab/lexicon.sqlite
cp neoanki.dictionary.ja-en.manifest.json Pack.neovocab/manifest.json
Scripts/neoanki-vocab export --pack Pack.neovocab --output ja-en.jsonl --metadata ja-en.metadata.json
```

`compile` reports whether the rebuilt database matches the one the metadata describes. Any
command-line option overrides its metadata field. `swift run neoanki-vocab help` lists every
command. The pack format and the JSONL schema are documented in NeoAnki2's
[`docs/OFFLINE_VOCABULARY.md`](https://github.com/neoanki2/neoanki2/blob/main/docs/OFFLINE_VOCABULARY.md).
The source pipelines that build these packs are maintained separately and not published; each
pack's manifest and `NOTICE.md` credit its sources.

## Publish a pack

```sh
Scripts/stage-pack.sh PATH/TO/Pack.neovocab           # export, prove the round trip, compress into staged/
python3 -I Scripts/catalog.py ID VERSION              # update catalog.json and packs/ from staged/
gh release create ID-VERSION staged/ID.* --title "TITLE VERSION" --notes "..."
git add catalog.json packs && git commit -m "Publish ID VERSION" && git push
python3 -I Scripts/prune-releases.py                  # delete the releases the catalog no longer uses
```

Upload the release before you push the catalog, because the app follows `catalog.json` on
`main` as soon as it changes. After the push, delete the pack's previous release, so only the
releases the catalog lists stay published. The app reads the catalog fresh each time and syncs
installed packs through iCloud, so nothing downloads an old release. `prune-releases.py` keeps
every release that `catalog.json` on `main` or the local copy uses (`--dry-run` lists what it
would delete). Keep the pack ID when you rebuild a pack, so the app offers the
new version as an update to the installed one. If the app's pack code changed, move the
submodule to that app revision first: `git -C neoanki2 checkout REVISION && git add neoanki2`.
