# Virtual Filesystem

[![Tests](https://github.com/Ykpern/virtual-filesystem/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/virtual-filesystem/actions/workflows/tests.yml)

A hierarchical filesystem is a useful data-structure exercise because traversal and path boundaries must behave consistently. This project replays virtual operations without touching real user files.

## How it works

The VFS stores a tree of in-memory directories and files and validates path traversal. The independent inventory normalizes POSIX-style paths, rejects parent traversal, verifies that write parents exist and totals bytes recursively under each virtual directory.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/virtual-filesystem.git
cd virtual-filesystem
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Run the standalone in-memory directory and file demonstration. It creates virtual paths only.

```sh
python filesystem_tree.py
```

## Input and sample results

`operations` describes mkdir, write and read actions using virtual absolute paths and text values for writes.

| Field | Shape in the fixture |
| --- | --- |
| `operations` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `rejected` | Core rejected operations | `1` |
| `engineering_analysis.directory_bytes` | Byte totals for virtual directories | `{"/": 5, "/docs": 5}` |
| `engineering_analysis.files` | Accepted file paths | `["/docs/a"]` |

The `engineering_analysis` section comes from `filesystem_index.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Create a nested directory and a file, then attempt a rejected path. Examine subtree byte accounting.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`filesystem_tree.py`](filesystem_tree.py) | Replay directory and file actions. |
| [`filesystem_replay.py`](filesystem_replay.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`filesystem_index.py`](filesystem_index.py) | Build subtree usage inventory. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Directory and file creation, listing, lookup and directory-overwrite prevention.

The scenario and `filesystem_index.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_filesystem_index.py`](test_filesystem_index.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['directory_bytes']['/docs'], 5)
self.assertEqual(report['rejected'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_filesystem_tree.py
python test_filesystem_replay.py
python test_server.py
python test_filesystem_index.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The VFS does not mount a real filesystem and has no POSIX permissions, links, storage blocks or persistence.

A natural next step would be to add deletion, metadata, permissions and serialization without touching host paths.
