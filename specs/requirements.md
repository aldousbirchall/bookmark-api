# Requirements Specification: bookmark-api

## Overview

REST API for managing bookmarks with CRUD operations, tag-based filtering, and SQLite persistence.

---

## REQ-001: Create Bookmark

- **Priority**: Must
- **Type**: Functional
- **EARS**: When the client sends a POST request to the bookmarks endpoint with a valid URL and title, the system shall create a new bookmark, assign it a unique integer ID and a creation timestamp, persist it to the database, and return the complete bookmark resource with HTTP 201.

**Acceptance Criteria**:

- GIVEN the API is running
  WHEN a POST request is sent with `{"url": "https://example.com", "title": "Example", "tags": ["test"]}`
  THEN the response status is 201 and the body contains the bookmark with a server-assigned `id` (integer), `created_at` (ISO 8601), and the submitted fields

- GIVEN the API is running
  WHEN a POST request is sent with `{"url": "https://example.com", "title": "Example"}` (no tags)
  THEN the response status is 201 and the bookmark has `tags` as an empty list

- GIVEN a bookmark was created
  WHEN the server is restarted and a GET request is sent for that bookmark
  THEN the bookmark is returned (persistence verified)

**Dependencies**: REQ-007 (persistence), REQ-008 (validation)

---

## REQ-002: List All Bookmarks

- **Priority**: Must
- **Type**: Functional
- **EARS**: When the client sends a GET request to the bookmarks collection endpoint, the system shall return all bookmarks as a JSON array with HTTP 200.

**Acceptance Criteria**:

- GIVEN no bookmarks exist
  WHEN a GET request is sent to the bookmarks endpoint
  THEN the response status is 200 and the body is an empty list `[]`

- GIVEN three bookmarks exist
  WHEN a GET request is sent to the bookmarks endpoint
  THEN the response status is 200 and the body is a list containing all three bookmarks

**Dependencies**: REQ-001

---

## REQ-003: Get Single Bookmark

- **Priority**: Must
- **Type**: Functional
- **EARS**: When the client sends a GET request to a bookmark resource endpoint with a valid ID, the system shall return that bookmark with HTTP 200. When the ID does not match any bookmark, the system shall return HTTP 404.

**Acceptance Criteria**:

- GIVEN a bookmark exists with ID 1
  WHEN a GET request is sent to the bookmark endpoint for ID 1
  THEN the response status is 200 and the body contains the bookmark

- GIVEN no bookmark exists with ID 999
  WHEN a GET request is sent to the bookmark endpoint for ID 999
  THEN the response status is 404

**Dependencies**: REQ-001

---

## REQ-004: Update Bookmark

- **Priority**: Must
- **Type**: Functional
- **EARS**: When the client sends a PUT request to a bookmark resource endpoint with a valid ID and valid update data, the system shall update the bookmark and return the updated resource with HTTP 200. When the ID does not match any bookmark, the system shall return HTTP 404.

**Acceptance Criteria**:

- GIVEN a bookmark exists with ID 1 and title "Old Title"
  WHEN a PUT request is sent to the bookmark endpoint for ID 1 with `{"url": "https://example.com", "title": "New Title", "tags": []}`
  THEN the response status is 200 and the returned bookmark has title "New Title"

- GIVEN a bookmark exists with ID 1
  WHEN a PUT request is sent to update it, then a GET request is sent for ID 1
  THEN the GET response reflects the updated data (update persists)

- GIVEN no bookmark exists with ID 999
  WHEN a PUT request is sent to the bookmark endpoint for ID 999
  THEN the response status is 404

**Dependencies**: REQ-001, REQ-008 (validation)

---

## REQ-005: Delete Bookmark

- **Priority**: Must
- **Type**: Functional
- **EARS**: When the client sends a DELETE request to a bookmark resource endpoint with a valid ID, the system shall delete the bookmark and return HTTP 200. When the ID does not match any bookmark, the system shall return HTTP 404.

**Acceptance Criteria**:

- GIVEN a bookmark exists with ID 1
  WHEN a DELETE request is sent to the bookmark endpoint for ID 1
  THEN the response status is 200

- GIVEN a bookmark existed with ID 1 and was deleted
  WHEN a GET request is sent for ID 1
  THEN the response status is 404 (bookmark is gone)

- GIVEN no bookmark exists with ID 999
  WHEN a DELETE request is sent to the bookmark endpoint for ID 999
  THEN the response status is 404

**Dependencies**: REQ-001

---

## REQ-006: Filter Bookmarks by Tag

- **Priority**: Must
- **Type**: Functional
- **EARS**: When the client sends a GET request to the bookmarks collection endpoint with a tag query parameter, the system shall return only bookmarks that contain that tag, with HTTP 200.

**Acceptance Criteria**:

- GIVEN bookmarks exist with tags ["python", "api"] and ["python", "web"] and ["rust"]
  WHEN a GET request is sent with query parameter `tag=python`
  THEN the response status is 200 and the body contains exactly the two bookmarks tagged "python"

- GIVEN bookmarks exist
  WHEN a GET request is sent with query parameter `tag=nonexistent`
  THEN the response status is 200 and the body is an empty list

**Dependencies**: REQ-001, REQ-002

---

## REQ-007: SQLite Persistence

- **Priority**: Must
- **Type**: Functional
- **EARS**: The system shall persist all bookmark data to a SQLite database file so that data survives application restarts.

**Acceptance Criteria**:

- GIVEN a bookmark was created via the API
  WHEN the application process is stopped and restarted
  THEN a GET request returns the previously created bookmark with all fields intact

- GIVEN multiple bookmarks were created, updated, and one deleted
  WHEN the application is restarted
  THEN the data reflects all prior operations (creates, updates, and deletes are durable)

**Dependencies**: None

---

## REQ-008: Input Validation

- **Priority**: Must
- **Type**: Functional
- **EARS**: When the client sends a request with missing or invalid fields, the system shall return HTTP 422 with a descriptive error body.

**Acceptance Criteria**:

- GIVEN the API is running
  WHEN a POST request is sent with no `url` field
  THEN the response status is 422

- GIVEN the API is running
  WHEN a POST request is sent with no `title` field
  THEN the response status is 422

- GIVEN the API is running
  WHEN a POST request is sent with `url` set to "not-a-url"
  THEN the response status is 422

- GIVEN the API is running
  WHEN a POST request is sent with `title` set to "" (empty string)
  THEN the response status is 422

- GIVEN the API is running
  WHEN a POST request is sent with `tags` set to "not-a-list"
  THEN the response status is 422

**Dependencies**: None

---

## REQ-009: Bookmark Data Model

- **Priority**: Must
- **Type**: Functional
- **EARS**: The system shall represent each bookmark with the following fields: `id` (integer, server-assigned, unique), `url` (string, required), `title` (string, required, non-empty), `tags` (list of strings, defaults to empty list), `created_at` (string, ISO 8601 format, server-assigned).

**Acceptance Criteria**:

- GIVEN a bookmark is created
  WHEN the response body is inspected
  THEN it contains all five fields with correct types: `id` is an integer, `url` and `title` are strings, `tags` is a list of strings, `created_at` is a valid ISO 8601 timestamp

- GIVEN two bookmarks are created
  WHEN their IDs are compared
  THEN the IDs are distinct integers

**Dependencies**: None

---

## REQ-010: JSON API Convention

- **Priority**: Must
- **Type**: Functional
- **EARS**: The system shall accept JSON request bodies (Content-Type: application/json) and return JSON response bodies with Content-Type: application/json for all endpoints.

**Acceptance Criteria**:

- GIVEN any successful API response
  WHEN the Content-Type header is inspected
  THEN it contains "application/json"

- GIVEN any request with a body
  WHEN the body is valid JSON
  THEN the system processes it correctly

**Dependencies**: None

---

## REQ-011: HTTP Status Codes

- **Priority**: Must
- **Type**: Functional
- **EARS**: The system shall return HTTP 201 for successful creation, HTTP 200 for successful read/update/delete, HTTP 404 when a referenced bookmark does not exist, and HTTP 422 for validation errors.

**Acceptance Criteria**:

- GIVEN a successful POST (create)
  THEN the response status is 201

- GIVEN a successful GET, PUT, or DELETE
  THEN the response status is 200

- GIVEN a GET, PUT, or DELETE for a non-existent bookmark ID
  THEN the response status is 404

- GIVEN a POST or PUT with invalid data
  THEN the response status is 422

**Dependencies**: None

---

## Requirements Summary

| ID | Title | Priority | Dependencies |
|----|-------|----------|--------------|
| REQ-001 | Create Bookmark | Must | REQ-007, REQ-008 |
| REQ-002 | List All Bookmarks | Must | REQ-001 |
| REQ-003 | Get Single Bookmark | Must | REQ-001 |
| REQ-004 | Update Bookmark | Must | REQ-001, REQ-008 |
| REQ-005 | Delete Bookmark | Must | REQ-001 |
| REQ-006 | Filter by Tag | Must | REQ-001, REQ-002 |
| REQ-007 | SQLite Persistence | Must | None |
| REQ-008 | Input Validation | Must | None |
| REQ-009 | Bookmark Data Model | Must | None |
| REQ-010 | JSON API Convention | Must | None |
| REQ-011 | HTTP Status Codes | Must | None |
