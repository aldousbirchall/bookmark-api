# Design Specification: bookmark-api

## Architecture Overview

A single-process FastAPI application with SQLite storage. The application has three layers:

1. **Routes** (API layer): FastAPI route handlers that accept requests, delegate to the database layer, and return responses.
2. **Schemas** (data contracts): Pydantic models defining request/response shapes and validation rules.
3. **Database** (persistence layer): A module encapsulating all SQLite operations behind a clean function interface.

There is no need for a repository abstraction, service layer, or dependency injection beyond what FastAPI provides natively. The application is small enough that direct function calls between layers are appropriate.

```
Client  -->  [FastAPI Routes]  -->  [Database Module]  -->  SQLite File
                  |
            [Pydantic Schemas]
```

---

## Package Structure

```
bookmark-api/
  src/
    app/
      __init__.py
      main.py          # FastAPI app instance, lifespan, CORS if needed
      routes.py         # All route handlers
      schemas.py        # Pydantic models (request/response)
      database.py       # SQLite connection management and queries
  tests/
    __init__.py
    conftest.py         # Shared fixtures (test client, test database)
    test_routes.py      # API-level tests via TestClient
    test_database.py    # Database layer unit tests
  Makefile
  requirements.txt
  pyproject.toml        # Optional, for metadata
```

---

## Data Model

### Database Schema

A single table `bookmarks`:

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| url | TEXT | NOT NULL |
| title | TEXT | NOT NULL |
| tags | TEXT | NOT NULL, DEFAULT '[]' (JSON-encoded list) |
| created_at | TEXT | NOT NULL (ISO 8601 string) |

Tags are stored as a JSON-encoded list of strings in a single TEXT column. This avoids a separate tags table and join queries for a simple use case. The database module is responsible for serialising/deserialising the tags field.

### Pydantic Schemas

**BookmarkCreate** (request body for POST):
- `url`: string, required, must be a valid URL
- `title`: string, required, must be non-empty (minimum length 1)
- `tags`: list of strings, optional, defaults to empty list

**BookmarkUpdate** (request body for PUT):
- `url`: string, required, must be a valid URL
- `title`: string, required, must be non-empty (minimum length 1)
- `tags`: list of strings, optional, defaults to empty list

**BookmarkResponse** (response body):
- `id`: integer
- `url`: string
- `title`: string
- `tags`: list of strings
- `created_at`: string (ISO 8601)

Note: BookmarkCreate and BookmarkUpdate have identical fields. They may share a base class or be the same model, at the implementer's discretion.

---

## API Endpoint Contracts

### POST /bookmarks

Create a new bookmark.

- **Request body**: BookmarkCreate
- **Success response**: 201, BookmarkResponse
- **Error response**: 422, validation error detail
- **Behaviour**: Assign a unique integer ID, set `created_at` to the current UTC time in ISO 8601 format, persist to database, return the complete bookmark.

### GET /bookmarks

List all bookmarks, optionally filtered by tag.

- **Query parameters**:
  - `tag` (string, optional): When provided, return only bookmarks whose tags list contains this value.
- **Success response**: 200, list of BookmarkResponse
- **Behaviour**: Return all bookmarks, or the filtered subset. Return an empty list if none match.

### GET /bookmarks/{bookmark_id}

Get a single bookmark by ID.

- **Path parameters**: `bookmark_id` (integer)
- **Success response**: 200, BookmarkResponse
- **Error response**: 404, error detail
- **Behaviour**: Look up the bookmark by ID. Return it if found, 404 if not.

### PUT /bookmarks/{bookmark_id}

Update an existing bookmark.

- **Path parameters**: `bookmark_id` (integer)
- **Request body**: BookmarkUpdate
- **Success response**: 200, BookmarkResponse
- **Error response**: 404, error detail; 422, validation error detail
- **Behaviour**: Look up the bookmark by ID. If found, update its url, title, and tags with the provided values. Do not modify `id` or `created_at`. Return the updated bookmark. If not found, 404.

### DELETE /bookmarks/{bookmark_id}

Delete a bookmark.

- **Path parameters**: `bookmark_id` (integer)
- **Success response**: 200, confirmation body (e.g. `{"ok": true}`)
- **Error response**: 404, error detail
- **Behaviour**: Look up the bookmark by ID. If found, delete it and return 200. If not found, 404.

---

## Component Interfaces

### database.py

This module manages the SQLite connection and exposes functions for bookmark operations. It handles:

- **Initialisation**: Create the bookmarks table if it does not exist (called at application startup).
- **Connection management**: Provide a database connection/path that the route handlers can use. The database file path should be configurable (e.g. via a module-level variable or environment variable) to allow tests to use an isolated database.

**Functions** (or equivalent interface):

| Function | Input | Output | Notes |
|----------|-------|--------|-------|
| `init_db` | database path | None | Creates table if not exists |
| `create_bookmark` | url, title, tags | dict (complete bookmark) | Assigns ID and created_at |
| `get_all_bookmarks` | optional tag filter | list of dicts | Filters by tag if provided |
| `get_bookmark` | bookmark_id | dict or None | Returns None if not found |
| `update_bookmark` | bookmark_id, url, title, tags | dict or None | Returns None if not found |
| `delete_bookmark` | bookmark_id | bool | True if deleted, False if not found |

The tag filter for `get_all_bookmarks` should match bookmarks whose JSON-encoded tags list contains the given tag string. The implementation approach (JSON functions, LIKE, or Python-side filtering) is left to the implementer.

### schemas.py

Pydantic models as described in the Data Model section. Validation rules:

- URL validation: use Pydantic's built-in URL validation or a reasonable equivalent
- Title: minimum length 1 (non-empty after stripping is acceptable, but at minimum must not be empty)
- Tags: list of strings, each tag is a non-empty string

### routes.py

FastAPI router with the five endpoints described above. Each handler:
1. Validates input via the Pydantic schema (automatic with FastAPI)
2. Calls the appropriate database function
3. Returns the response with the correct status code

### main.py

- Creates the FastAPI application instance
- Includes the router from routes.py
- Calls `init_db` at startup (via a lifespan handler or startup event)
- Configures the database path (defaulting to a file like `bookmarks.db` in the working directory)

---

## Technology Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Language | Python 3.9+ | Per requirements |
| Framework | FastAPI | Per requirements; automatic validation, OpenAPI docs |
| Database | SQLite via stdlib `sqlite3` | No external dependency; sufficient for single-process use |
| Schemas | Pydantic v2 (bundled with FastAPI) | Request/response validation and serialisation |
| Tag storage | JSON-encoded TEXT column | Avoids join table complexity for a simple use case |
| Testing | pytest + FastAPI TestClient | Per requirements; TestClient enables API-level testing without running a server |
| Build | Makefile | Per requirements |
| Server | uvicorn | Standard ASGI server for FastAPI |

---

## Traceability Matrix

| Requirement | Component(s) | Task(s) |
|-------------|-------------|---------|
| REQ-001 Create Bookmark | routes.py, database.py, schemas.py | T-03, T-04, T-05 |
| REQ-002 List Bookmarks | routes.py, database.py | T-04, T-05 |
| REQ-003 Get Bookmark | routes.py, database.py | T-04, T-05 |
| REQ-004 Update Bookmark | routes.py, database.py, schemas.py | T-03, T-04, T-05 |
| REQ-005 Delete Bookmark | routes.py, database.py | T-04, T-05 |
| REQ-006 Filter by Tag | routes.py, database.py | T-04, T-05 |
| REQ-007 SQLite Persistence | database.py, main.py | T-02, T-06 |
| REQ-008 Input Validation | schemas.py, routes.py | T-03, T-05 |
| REQ-009 Data Model | schemas.py, database.py | T-02, T-03 |
| REQ-010 JSON Convention | FastAPI default, schemas.py | T-03, T-05 |
| REQ-011 Status Codes | routes.py | T-04, T-05 |
