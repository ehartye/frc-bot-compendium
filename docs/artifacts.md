# Private study materials

Run these commands from the checkout with Python 3.14 or newer. The inventory works offline. It reads public records, refreshes references, and preserves imported versions and access failures in `local/phase5/library/manifest.json`. Use one writer at a time. Back up the ignored directory privately before removing a checkout.

```sh
python tools/artifacts.py
python tools/artifacts.py --find 2022-67
python tools/artifacts.py --find 2022-67/double-intake
python tools/artifacts.py --verify
```

Each search result is one JSON line per URL. An example ID finds the citations attached to that mechanism or decision. Use a robot ID for the broader study set or paste an original URL in quotes. Results include local paths. Keep them out of site files and published data.

## How to read a result

- `refs` retains each robot, source ID and original locator, including fragments. A source includes its publisher and read date. An asset preserves its category, description, declared format, access state and citing source. The citing publisher can differ from the file publisher. A withheld asset stays attached to the refusal. A preview is separate from the linked work.
- The key normalizes scheme and hostname case, default ports and YouTube watch and short links by video ID. It drops fragments but preserves other query strings. Different forum posts keep separate keys. An empty reference list means the record has left the current inventory.
- Each distinct SHA-256 digest in `versions` identifies file content. `file` means imported bytes. `url` means extracted Markdown from the canonical URL. `same-topic` means a discussion matched by topic number. Check the actual post, author, season and variant before relying on it. Video metadata and partial extracts may lack the operation being investigated. Counts can overlap.
- An empty version list means link only. `failures` includes earlier failed attempts even after a later success. Unknown licenses stay unknown. All material remains link-only for public redistribution, even with a recorded license.

## Import a release

Use an authorized private download or capture workflow. Stage files and a UTF-8 JSON Lines ledger together in an ignored directory such as `local/incoming/`. Use only URLs already in the inventory. Record the actual publisher, access date and observed format for a download. Optional `resolved_url` records a verified redirect and `license` records a checked license. Omit credentials and temporary signed links. These illustrative URLs need replacing.

```jsonl
{"url":"https://example.org/robot","file":"release.zip","publisher":"Example Robotics","accessed":"2026-05-01","format":"application/zip"}
{"url":"https://example.org/binder","accessed":"2026-05-01","error":"HTTP 404"}
```

```sh
python tools/artifacts.py --ingest local/incoming/downloads.jsonl --verify
```

The importer treats bytes as opaque, never unpacking or executing them. Check the response before import. A sign-in page saved as a ZIP is still a sign-in page. Each successful import stores one copy in `objects/<sha256>` across URLs. Reimporting identical bytes updates metadata. Changed bytes add a version. Missing, empty or out-of-directory inputs leave a failure record. Inspect the manifest before removing staging files.

## Reuse extracted text

`python tools/artifacts.py --clippings PATH --verify` replaces Markdown pointers with matches from one trusted private directory of immutable top-level Markdown captures. Each file needs frontmatter with `source` and a 64-character lowercase hexadecimal `source-hash`. Include `created` for the access date and `fidelity` for extraction limits. Restricted, retired and quarantined entries are excluded. The source hash comes from the capture tool. The inventory independently hashes the entire file, including metadata. No capture body is copied. Keep the directory available for verification.

If a capture tool confirms identical extracted text under a second URL, record `url`, `accessed` and `source_hash` in a ledger row. Use the confirmed text digest, never a title match. The inventory resolves it against indexed Markdown and labels the pointer `source-hash`. Unresolved digests remain in `duplicates` without adding a version.

Run `--verify` alone to check previously recorded file hashes before refreshing pointers. A missing or changed file fails verification. The public site builder reads the public records independently.
