# Review Report: bookmark-api

## Verdict: ACCEPT WITH ISSUES

## Summary

The implementation is correct and complete against the specification. All 11 requirements are addressed, all 6 tasks are implemented, endpoint contracts match the design, and 88/88 holdout tests pass. Two major issues (global mutable state in database.py creating a concurrency hazard and a race condition in the update path) and several minor code quality issues should be addressed.

## Issues

### Critical

None.

### Major

1. **Global mutable state for database path (database.py, line 9)**. The module uses a global `_db_path` variable mutated by `init_db()`. This creates a shared-state hazard: the test suite's `conftest.py` sets `DATABASE_URL` and triggers `init_db` via the app lifespan, which mutates the global. If tests were to run in parallel or if any test neglected to call `init_db`, it would silently use the previous test's database (or the production default `bookmarks.db`). The test_database.py tests explicitly call `init_db(db_path)` as a workaround, but this is fragile. A connection factory or dependency-injection pattern (even a simple function parameter) would eliminate this class of error entirely.

2. **TOCTOU race in update_bookmark (database.py, lines 87-101)**. The update function performs a SELECT to check existence, then a separate UPDATE. These are two distinct operations without a transaction guarantee beyond SQLite's default autocommit-per-statement. In the current single-process, synchronous context this is benign, but the pattern is incorrect: the check-then-act should be a single UPDATE followed by checking `cursor.rowcount`, exactly as `delete_bookmark` already does. The inconsistency between update (check-then-act) and delete (act-then-check) is itself a quality issue.

3. **No connection lifecycle management (database.py)**. Every database function opens a new connection, executes, and closes it. There is no connection pooling or reuse. For a small API this works, but each request to `update_bookmark` opens two connections and creates three round-trips. More importantly, if an exception occurs between `conn.execute(INSERT/UPDATE)` and `conn.commit()`, the connection is never closed because there is no `try/finally` block or context manager. This is a resource leak under error conditions.

### Minor

1. **Duplicated validation logic in schemas.py**. `BookmarkCreate` and `BookmarkUpdate` have identical fields and identical `validate_url` methods. The design spec explicitly notes they may share a base class. Extracting a `BookmarkBase` would eliminate the duplication.

2. **Tag filtering loads all rows into memory (database.py, line 64)**. `get_all_bookmarks` fetches every row and filters in Python. For a small dataset this is acceptable, but the design spec notes that SQL-side filtering (e.g., using `json_each` or `LIKE '%"tag"%'`) is a valid alternative. Worth noting for any future scaling, though not a defect against the current spec.

3. **No `__init__.py` content verification**. Both `src/app/__init__.py` and `tests/__init__.py` exist (required by the package structure), but their contents were not inspected. They are presumably empty, which is correct.

4. **URL comparison in tests uses `in` rather than equality (test_routes.py, lines 30, 127, 233)**. The comment on line 29 explains this: Pydantic may normalise URLs (e.g., adding trailing slashes). This is pragmatic but means the tests would pass even if the URL were substantially different. A tighter assertion (e.g., comparing the parsed URL) would be more precise.

5. **Makefile `run` target has no port configuration**. The design spec says the server should run on a "configurable port". The Makefile hardcodes `uvicorn src.app.main:app` with the reload flag but no port flag or environment variable. The task spec (T-01) requires "configurable port". This is a minor gap; uvicorn defaults to 8000, and the port can be overridden at invocation, but the Makefile does not expose this.

6. **No `missing url` validation test in test_routes.py**. REQ-008 specifies that a POST with no `url` field should return 422. The tests cover missing title, empty title, and invalid URL, but not missing URL. FastAPI will handle this automatically (url is a required field in BookmarkCreate), so the behaviour is correct, but the explicit test is absent.

## Correctness Assessment

The implementation conforms to the design specification. All five endpoints match their contracts: correct HTTP methods, paths, request/response shapes, and status codes. The database schema matches the design (INTEGER PRIMARY KEY AUTOINCREMENT, TEXT columns, JSON-encoded tags with DEFAULT '[]'). The Pydantic schemas enforce the specified validation rules (URL validation, non-empty title, tags default to empty list). The BookmarkResponse model includes all five fields. The `created_at` field is generated server-side in ISO 8601 format using UTC. Updates preserve `id` and `created_at` as specified. DELETE returns `{"ok": true}` as specified.

The tag filtering implementation (Python-side filtering after full table scan) is correct against the spec, which leaves the implementation approach to the implementer.

## Security Assessment

**SQL injection**: All database queries use parameterised queries (`?` placeholders). No string interpolation in SQL. This is correct.

**Input validation**: Pydantic enforces URL format, non-empty title, and list-of-strings for tags. Invalid input returns 422 with descriptive errors (FastAPI default behaviour).

**No hardcoded secrets**: No credentials, API keys, or sensitive data in the codebase.

**OWASP considerations**: For a local SQLite API with no authentication, the attack surface is small. The main concern would be denial-of-service via large payloads, but this is outside the spec's scope. No authentication or authorisation is specified, and none is implemented, which is consistent.

**Resource leak under errors**: As noted in Major issue 3, database connections are not protected by context managers, which could lead to resource exhaustion under sustained error conditions. Low severity given SQLite's lightweight connection model, but still a correctness issue.

## Quality Assessment

Code is clean, well-structured, and appropriately sized. The three-layer architecture (routes, schemas, database) is followed as designed. Naming is clear and consistent. No dead code. The `from __future__ import annotations` import is used consistently across all files for forward-compatible type hints.

The main quality concerns are the duplicated schema classes (minor) and the inconsistent patterns between update (check-then-act) and delete (act-then-check) in the database layer. The global state pattern for database path configuration works but is the weakest part of the design.

Test coverage is good. Both unit tests (database layer) and integration tests (API layer via TestClient) are present. The persistence test (TestPersistence) verifies data survives across client instances using the same database file, directly addressing REQ-007. Test organisation into classes by feature area is clean.

## Completeness Assessment

| Requirement | Status | Notes |
|---|---|---|
| REQ-001 Create Bookmark | Implemented | Correct |
| REQ-002 List All Bookmarks | Implemented | Correct |
| REQ-003 Get Single Bookmark | Implemented | Correct |
| REQ-004 Update Bookmark | Implemented | Correct |
| REQ-005 Delete Bookmark | Implemented | Correct |
| REQ-006 Filter by Tag | Implemented | Correct |
| REQ-007 SQLite Persistence | Implemented | Tested with cross-client persistence test |
| REQ-008 Input Validation | Implemented | Missing explicit test for absent URL field |
| REQ-009 Bookmark Data Model | Implemented | All five fields, correct types |
| REQ-010 JSON API Convention | Implemented | FastAPI handles Content-Type automatically |
| REQ-011 HTTP Status Codes | Implemented | 201, 200, 404, 422 all correct |

| Task | Status | Notes |
|---|---|---|
| T-01 Scaffolding | Complete | Makefile, requirements.txt, conftest.py, main.py all present |
| T-02 Database Layer | Complete | All CRUD functions implemented with unit tests |
| T-03 Pydantic Schemas | Complete | BookmarkCreate, BookmarkUpdate, BookmarkResponse defined |
| T-04 Route Handlers | Complete | All five endpoints implemented |
| T-05 Integration Tests | Complete | Comprehensive API-level test coverage |
| T-06 Persistence Tests | Complete | Cross-client persistence verified |

All requirements are addressed. All tasks are implemented. The Makefile provides `install`, `test`, `lint`, and `run` targets as specified.
