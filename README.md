# bookmark-api

REST API for managing bookmarks with CRUD operations, tag-based filtering, and SQLite persistence.

## Quick Start

```bash
make install
make run        # starts on http://localhost:8000
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | /bookmarks | Create a bookmark |
| GET | /bookmarks | List all bookmarks (optional `?tag=` filter) |
| GET | /bookmarks/{id} | Get a single bookmark |
| PUT | /bookmarks/{id} | Update a bookmark |
| DELETE | /bookmarks/{id} | Delete a bookmark |

## Data Model

Each bookmark has: `id` (integer), `url` (string), `title` (string), `tags` (list of strings), `created_at` (ISO 8601).

## Development

```bash
make test       # run tests
make lint       # run ruff
```

## Technology

Python 3.9+, FastAPI, SQLite, Pydantic v2.
