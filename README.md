# Virtual Filesystem

In-memory hierarchical filesystem with mkdir, write, read and list operations. The virtual filesystem does not touch host files.

## Run

```sh
python app.py
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Hierarchical data structures

Represent directories as dictionaries and make file operations walk POSIX-style virtual path components.

## Data contract and behavior

Absolute virtual paths are required, and parent traversal is rejected. File values are in-memory strings or bytes.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Directory and file creation, listing, lookup and directory-overwrite prevention.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add deletion, metadata, permissions and serialization without touching host paths.
