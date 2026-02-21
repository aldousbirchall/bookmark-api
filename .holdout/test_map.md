# Test Map: Requirement-to-Test Traceability

## REQ-001: Create Bookmark

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ001_create_bookmark.py | test_create_with_all_fields |
| AC1 | test_REQ001_create_bookmark.py | test_create_returns_server_assigned_id |
| AC1 | test_REQ001_create_bookmark.py | test_create_returns_server_assigned_created_at |
| AC2 | test_REQ001_create_bookmark.py | test_create_without_tags_defaults_to_empty_list |
| AC3 | test_REQ001_create_bookmark.py | test_create_persists_bookmark |
| Extra | test_REQ001_create_bookmark.py | test_create_multiple_bookmarks_distinct_ids |
| Extra | test_REQ001_create_bookmark.py | test_create_with_multiple_tags |
| Extra | test_REQ001_create_bookmark.py | test_create_with_empty_tags_list |

## REQ-002: List All Bookmarks

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ002_list_bookmarks.py | test_list_empty |
| AC2 | test_REQ002_list_bookmarks.py | test_list_returns_all_bookmarks |
| Extra | test_REQ002_list_bookmarks.py | test_list_returns_complete_bookmark_objects |
| Extra | test_REQ002_list_bookmarks.py | test_list_after_creating_one |
| Extra | test_REQ002_list_bookmarks.py | test_list_preserves_bookmark_data |

## REQ-003: Get Single Bookmark

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ003_get_bookmark.py | test_get_existing_bookmark |
| AC2 | test_REQ003_get_bookmark.py | test_get_nonexistent_bookmark_returns_404 |
| Extra | test_REQ003_get_bookmark.py | test_get_returns_all_fields |
| Extra | test_REQ003_get_bookmark.py | test_get_returns_correct_bookmark_among_many |
| Extra | test_REQ003_get_bookmark.py | test_get_nonexistent_high_id |

## REQ-004: Update Bookmark

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ004_update_bookmark.py | test_update_title |
| AC2 | test_REQ004_update_bookmark.py | test_update_persists |
| AC3 | test_REQ004_update_bookmark.py | test_update_nonexistent_returns_404 |
| Extra | test_REQ004_update_bookmark.py | test_update_url |
| Extra | test_REQ004_update_bookmark.py | test_update_tags |
| Extra | test_REQ004_update_bookmark.py | test_update_preserves_id_and_created_at |
| Extra | test_REQ004_update_bookmark.py | test_update_does_not_affect_other_bookmarks |

## REQ-005: Delete Bookmark

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ005_delete_bookmark.py | test_delete_existing_bookmark |
| AC2 | test_REQ005_delete_bookmark.py | test_get_after_delete_returns_404 |
| AC3 | test_REQ005_delete_bookmark.py | test_delete_nonexistent_returns_404 |
| Extra | test_REQ005_delete_bookmark.py | test_delete_removes_from_listing |
| Extra | test_REQ005_delete_bookmark.py | test_double_delete_returns_404 |
| Extra | test_REQ005_delete_bookmark.py | test_delete_does_not_affect_other_bookmarks |

## REQ-006: Filter Bookmarks by Tag

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ006_filter_by_tag.py | test_filter_by_existing_tag |
| AC2 | test_REQ006_filter_by_tag.py | test_filter_by_nonexistent_tag |
| Extra | test_REQ006_filter_by_tag.py | test_filter_returns_only_matching |
| Extra | test_REQ006_filter_by_tag.py | test_filter_by_tag_shared_across_some |
| Extra | test_REQ006_filter_by_tag.py | test_filter_on_empty_database |
| Extra | test_REQ006_filter_by_tag.py | test_no_filter_returns_all |

## REQ-007: SQLite Persistence

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ007_persistence.py | test_created_bookmark_survives_restart |
| AC2 | test_REQ007_persistence.py | test_all_operations_durable |

## REQ-008: Input Validation

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ008_input_validation.py | test_missing_url |
| AC2 | test_REQ008_input_validation.py | test_missing_title |
| AC3 | test_REQ008_input_validation.py | test_invalid_url |
| AC4 | test_REQ008_input_validation.py | test_empty_title |
| AC5 | test_REQ008_input_validation.py | test_tags_not_a_list |
| Extra | test_REQ008_input_validation.py | test_missing_both_url_and_title |
| Extra | test_REQ008_input_validation.py | test_url_null |
| Extra | test_REQ008_input_validation.py | test_title_null |
| Extra | test_REQ008_input_validation.py | test_tags_contains_non_string |
| Extra | test_REQ008_input_validation.py | test_update_with_invalid_url |
| Extra | test_REQ008_input_validation.py | test_update_with_empty_title |
| Extra | test_REQ008_input_validation.py | test_validation_returns_descriptive_body |

## REQ-009: Bookmark Data Model

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ009_data_model.py | test_all_fields_present_with_correct_types |
| AC2 | test_REQ009_data_model.py | test_two_bookmarks_have_distinct_ids |
| Extra | test_REQ009_data_model.py | test_created_at_is_reasonable_timestamp |
| Extra | test_REQ009_data_model.py | test_id_is_positive_integer |
| Extra | test_REQ009_data_model.py | test_default_tags_is_list |
| Extra | test_REQ009_data_model.py | test_get_response_has_same_model |

## REQ-009: Property-Based (Hypothesis)

| Property | Test File | Test Name |
|---|---|---|
| P1 | test_REQ009_property_data_model.py | test_created_bookmark_has_correct_structure |
| P2 | test_REQ009_property_data_model.py | test_id_is_always_positive |
| P3 | test_REQ009_property_data_model.py | test_tags_roundtrip |
| P4 | test_REQ009_property_data_model.py | test_created_at_is_valid_iso8601 |
| P5 | test_REQ009_property_data_model.py | test_distinct_creates_yield_distinct_ids |

## REQ-010: JSON API Convention

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ010_json_convention.py | test_post_response_content_type |
| AC1 | test_REQ010_json_convention.py | test_get_list_response_content_type |
| AC1 | test_REQ010_json_convention.py | test_get_single_response_content_type |
| AC1 | test_REQ010_json_convention.py | test_put_response_content_type |
| AC1 | test_REQ010_json_convention.py | test_delete_response_content_type |
| AC2 | test_REQ010_json_convention.py | test_valid_json_body_processed |
| Extra | test_REQ010_json_convention.py | test_404_response_content_type |
| Extra | test_REQ010_json_convention.py | test_422_response_content_type |

## REQ-011: HTTP Status Codes

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ011_status_codes.py | test_create_returns_201 |
| AC2 | test_REQ011_status_codes.py | test_get_list_returns_200 |
| AC2 | test_REQ011_status_codes.py | test_get_single_returns_200 |
| AC2 | test_REQ011_status_codes.py | test_put_returns_200 |
| AC2 | test_REQ011_status_codes.py | test_delete_returns_200 |
| AC3 | test_REQ011_status_codes.py | test_get_nonexistent_returns_404 |
| AC3 | test_REQ011_status_codes.py | test_put_nonexistent_returns_404 |
| AC3 | test_REQ011_status_codes.py | test_delete_nonexistent_returns_404 |
| AC4 | test_REQ011_status_codes.py | test_post_invalid_returns_422 |
| AC4 | test_REQ011_status_codes.py | test_put_invalid_returns_422 |

## Structural Tests

| Concern | Test File | Test Name |
|---|---|---|
| POST exists | test_structure.py | test_post_bookmarks_endpoint_exists |
| GET list exists | test_structure.py | test_get_bookmarks_endpoint_exists |
| GET by ID exists | test_structure.py | test_get_bookmark_by_id_endpoint_exists |
| PUT exists | test_structure.py | test_put_bookmark_endpoint_exists |
| DELETE exists | test_structure.py | test_delete_bookmark_endpoint_exists |
| Tag filter accepted | test_structure.py | test_get_bookmarks_with_tag_param_accepted |
| Unknown path 404 | test_structure.py | test_nonexistent_endpoint_returns_404 |
| App importable | test_structure.py | test_app_is_importable |

## Coverage Summary

| Requirement | Acceptance Criteria | Tests (AC) | Tests (Extra/Property) | Total |
|---|---|---|---|---|
| REQ-001 | 3 | 5 | 3 | 8 |
| REQ-002 | 2 | 2 | 3 | 5 |
| REQ-003 | 2 | 2 | 3 | 5 |
| REQ-004 | 3 | 3 | 4 | 7 |
| REQ-005 | 3 | 3 | 3 | 6 |
| REQ-006 | 2 | 2 | 4 | 6 |
| REQ-007 | 2 | 2 | 0 | 2 |
| REQ-008 | 5 | 5 | 7 | 12 |
| REQ-009 | 2 | 2 | 4+5 | 11 |
| REQ-010 | 2 | 6 | 2 | 8 |
| REQ-011 | 4 | 10 | 0 | 10 |
| Structure | - | 0 | 8 | 8 |
| **Total** | **30** | **42** | **46** | **88** |

All 30 acceptance criteria have at least one dedicated test. Every test is black-box (HTTP only), isolated (fresh DB per test), and independent of execution order.
