# Task Breakdown: bookmark-api

## Dependency Graph

```
T-01 (Scaffold)
  |
  +---> T-02 (Database) --+
  |                        |
  +---> T-03 (Schemas) ----+---> T-04 (Routes) ---> T-05 (Integration Tests)
                                                         |
                                                         v
                                                    T-06 (Persistence Tests)
```

## Critical Path

```
T-01 --> T-02 --> T-04 --> T-05 --> T-06
```

T-03 can run in parallel with T-02 since they share no data dependency, only a common dependency on T-01. T-04 requires both T-02 and T-03 to be complete.

---

## T-01: Project Scaffolding

- **Component**: Build infrastructure
- **Files**: `Makefile`, `requirements.txt`, `src/app/__init__.py`, `src/app/main.py`, `tests/__init__.py`, `tests/conftest.py`
- **Dependencies**: None
- **Complexity**: Low
- **Description**: Set up the project structure, install dependencies, and create the FastAPI application entry point. The Makefile should include targets for: `install` (pip install dependencies), `run` (start the server), `test` (run pytest), and `lint` (optional).

**Acceptance Criteria**:
- `make install` installs all dependencies successfully
- `make test` runs pytest (even if no tests exist yet, it should not error)
- `make run` starts the FastAPI server on a configurable port
- `src/app/main.py` creates a FastAPI app instance that returns a response on the root endpoint or health check
- `tests/conftest.py` provides a TestClient fixture using a temporary/test database

---

## T-02: Database Layer

- **Component**: `src/app/database.py`
- **Files**: `src/app/database.py`, `tests/test_database.py`
- **Dependencies**: T-01
- **Complexity**: Medium
- **Traces to**: REQ-007, REQ-009

**Description**: Implement the SQLite database module with table initialisation and all CRUD functions as specified in the design (init_db, create_bookmark, get_all_bookmarks, get_bookmark, update_bookmark, delete_bookmark). Tags are stored as JSON-encoded text. The database path must be configurable for testing.

**Acceptance Criteria**:
- `init_db` creates the bookmarks table if it does not exist
- `create_bookmark` returns a complete bookmark dict with server-assigned id and created_at
- `get_all_bookmarks` returns all bookmarks; with a tag parameter, returns only matching bookmarks
- `get_bookmark` returns a bookmark dict or None
- `update_bookmark` updates fields and returns the updated bookmark, or returns None if not found
- `delete_bookmark` returns True if deleted, False if not found
- All functions operate correctly against a fresh database (no pre-existing state assumed)
- Unit tests in `test_database.py` cover each function, including edge cases (not found, empty database, tag filtering)

---

## T-03: Pydantic Schemas

- **Component**: `src/app/schemas.py`
- **Files**: `src/app/schemas.py`
- **Dependencies**: T-01
- **Complexity**: Low
- **Traces to**: REQ-008, REQ-009, REQ-010

**Description**: Define BookmarkCreate, BookmarkUpdate, and BookmarkResponse Pydantic models. Implement validation: URL must be valid, title must be non-empty, tags must be a list of strings defaulting to an empty list.

**Acceptance Criteria**:
- BookmarkCreate rejects missing url, missing title, invalid url, empty title
- BookmarkCreate accepts valid input and defaults tags to []
- BookmarkResponse includes all five fields (id, url, title, tags, created_at)
- Validation errors produce 422 responses when used with FastAPI (verified in integration)

---

## T-04: Route Handlers

- **Component**: `src/app/routes.py`
- **Files**: `src/app/routes.py`
- **Dependencies**: T-02, T-03
- **Complexity**: Medium
- **Traces to**: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-011

**Description**: Implement all five API endpoints (POST, GET collection, GET single, PUT, DELETE) as specified in the design. Wire route handlers to the database functions and schema models. Return correct HTTP status codes.

**Acceptance Criteria**:
- POST /bookmarks with valid data returns 201 and the created bookmark
- GET /bookmarks returns 200 and a list of all bookmarks
- GET /bookmarks?tag=X returns 200 and only bookmarks with that tag
- GET /bookmarks/{id} returns 200 with the bookmark, or 404
- PUT /bookmarks/{id} returns 200 with the updated bookmark, or 404
- DELETE /bookmarks/{id} returns 200, or 404
- Invalid input returns 422

---

## T-05: Integration Tests

- **Component**: `tests/test_routes.py`
- **Files**: `tests/test_routes.py`
- **Dependencies**: T-04
- **Complexity**: Medium
- **Traces to**: REQ-001 through REQ-011

**Description**: Write API-level integration tests using FastAPI's TestClient. Tests exercise the full stack (routes, schemas, database) through HTTP requests. Each test should use an isolated test database (provided by conftest.py fixture).

**Acceptance Criteria**:
- Tests cover the complete CRUD lifecycle: create, read, update, delete
- Tests verify 404 responses for non-existent bookmark IDs
- Tests verify 422 responses for invalid input (missing url, missing title, invalid url, empty title)
- Tests verify tag filtering returns correct subsets
- Tests verify response structure matches BookmarkResponse schema (all five fields present, correct types)
- Tests verify that creating a bookmark without tags defaults to an empty list
- All tests pass with `make test`

---

## T-06: Persistence Verification

- **Component**: `tests/test_routes.py` (additional test) or separate test
- **Files**: `tests/test_routes.py`
- **Dependencies**: T-05
- **Complexity**: Low
- **Traces to**: REQ-007

**Description**: Add a test that verifies data persists across application restarts. This means creating a bookmark, constructing a new TestClient (simulating a restart with the same database file), and verifying the bookmark is still retrievable.

**Acceptance Criteria**:
- A bookmark created with one TestClient instance is retrievable from a second TestClient instance using the same database file
- Covers the core persistence guarantee: data survives process restart

---

## Task Summary

| Task | Title | Dependencies | Complexity | Key Requirements |
|------|-------|-------------|------------|-----------------|
| T-01 | Project Scaffolding | None | Low | Infrastructure |
| T-02 | Database Layer | T-01 | Medium | REQ-007, REQ-009 |
| T-03 | Pydantic Schemas | T-01 | Low | REQ-008, REQ-009, REQ-010 |
| T-04 | Route Handlers | T-02, T-03 | Medium | REQ-001-006, REQ-011 |
| T-05 | Integration Tests | T-04 | Medium | REQ-001-011 |
| T-06 | Persistence Tests | T-05 | Low | REQ-007 |
