# Virtual Filesystem

A hierarchical filesystem is a useful data-structure exercise because traversal and path boundaries must behave consistently. This project replays virtual operations without touching real user files.

[![Tests](https://github.com/Ykpern/virtual-filesystem/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/virtual-filesystem/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/virtual-filesystem.git
cd virtual-filesystem
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Run the standalone in-memory directory and file demonstration. It creates virtual paths only.

```sh
python filesystem_tree.py
```

## A directory, a file and a rejected path

The example creates `/docs`, writes and reads `/docs/a`, then tries a parent-traversal path. One operation is rejected; the inventory attributes five bytes to both `/docs` and the containing root.

`operations` describes mkdir, write and read actions using virtual absolute paths and text values for writes.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "operations": [
    {
      "type": "mkdir",
      "path": "/docs"
    },
    {
      "type": "write",
      "path": "/docs/a",
      "value": "hello"
    },
    {
      "type": "read",
      "path": "/docs/a"
    },
    {
      "type": "write",
      "path": "/../bad",
      "value": "x"
    }
  ]
}
```

- Core rejected operations: `1` (`rejected`)
- Byte totals for virtual directories: `{"/": 5, "/docs": 5}` (`engineering_analysis.directory_bytes`)
- Accepted file paths: `["/docs/a"]` (`engineering_analysis.files`)

## Virtual path handling must not touch the host

The VFS stores a tree of in-memory directories and files and validates path traversal. The independent inventory normalizes POSIX-style paths, rejects parent traversal, verifies that write parents exist and totals bytes recursively under each virtual directory.

Normalize and validate components before walking the in-memory tree. Subtree sizes aggregate descendants, so the same file legitimately contributes to multiple ancestor totals.

### Virtual path and subtree inventory

The independent inventory normalizes virtual absolute paths and rejects unsupported parent traversal before applying directory or write operations.

```mermaid
flowchart TD
    START["Initialize root directory"] --> A
    A["Virtual operation and path"] --> B{"Absolute path without parent traversal?"}
    B -->|No| X["Count rejected path"]
    B -->|Yes| C["Normalize POSIX components"]
    C --> D{"Operation type"}
    D -->|Mkdir| E{"Parent directory exists?"}
    D -->|Write| F{"Parent directory exists?"}
    D -->|Read| G["No inventory mutation"]
    E -->|No| X
    E -->|Yes| H["Add directory"]
    F -->|No| X
    F -->|Yes| I["Store file content"]
    H --> J{"More operations?"}
    I --> J
    G --> J
    X --> J
    J -->|Yes| A
    J -->|No| K["Sum bytes per directory subtree"]
    K --> L["Virtual file list and directory usage"]
```

### Source paths

- [`filesystem_tree.py`](filesystem_tree.py) — Replay directory and file actions. Code: `VFS`.
- [`filesystem_replay.py`](filesystem_replay.py) — Virtual file manifest (scenario orchestration). Code: `base_run`, `run`.
- [`filesystem_index.py`](filesystem_index.py) — Build subtree usage inventory. Code: `normalize`, `analyze`.

## Try another case

Create a nested directory and a file, then attempt a rejected path. Examine subtree byte accounting.

## Check the implementation

Core checks: Directory and file creation, listing, lookup and directory-overwrite prevention.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_filesystem_tree.py
python test_filesystem_replay.py
python test_server.py
python test_filesystem_index.py
python test_client.py
python test_batch_runner.py
```

[`test_filesystem_index.py`](test_filesystem_index.py) checks the sample invariants, including:

```python
self.assertEqual(report['directory_bytes']['/docs'], 5)
self.assertEqual(report['rejected'], 1)
```

## Known limitations

The VFS does not mount a real filesystem and has no POSIX permissions, links, storage blocks or persistence.

Further work: Add deletion, metadata, permissions and serialization without touching host paths.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
