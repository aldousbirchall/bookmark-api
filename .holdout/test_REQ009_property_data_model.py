"""
REQ-009: Property-Based Tests for Bookmark Data Model

Uses Hypothesis to generate varied bookmark inputs and verify that
the data model invariants always hold.

Properties tested:
  P1 - Created bookmark always has all five fields with correct types
  P2 - ID is always a positive integer
  P3 - Tags are always returned as a list of strings
  P4 - created_at is always a valid ISO 8601 timestamp
  P5 - Distinct creation requests yield distinct IDs
"""
from datetime import datetime

from hypothesis import HealthCheck, given, settings, strategies as st


# Strategy for valid URLs
urls = st.from_regex(
    r"https://[a-z]{3,12}\.(com|org|net)/[a-z0-9]{1,20}",
    fullmatch=True,
)

# Strategy for non-empty titles
titles = st.text(
    alphabet=st.characters(whitelist_categories=("L", "N", "P", "Z")),
    min_size=1,
    max_size=100,
).filter(lambda t: t.strip() != "")

# Strategy for tag lists
tag = st.text(
    alphabet=st.characters(whitelist_categories=("L", "N")),
    min_size=1,
    max_size=30,
)
tag_lists = st.lists(tag, min_size=0, max_size=10)


class TestPropertyDataModel:
    """Property-based tests for data model invariants."""

    @given(url=urls, title=titles, tags=tag_lists)
    @settings(
        max_examples=30,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_created_bookmark_has_correct_structure(self, client, url, title, tags):
        """P1: Every created bookmark has all five fields with correct types."""
        resp = client.post(
            "/bookmarks",
            json={"url": url, "title": title, "tags": tags},
        )
        assert resp.status_code == 201
        body = resp.json()

        assert isinstance(body["id"], int)
        assert isinstance(body["url"], str)
        assert isinstance(body["title"], str)
        assert isinstance(body["tags"], list)
        assert isinstance(body["created_at"], str)

    @given(url=urls, title=titles)
    @settings(
        max_examples=20,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_id_is_always_positive(self, client, url, title):
        """P2: ID is always a positive integer."""
        resp = client.post(
            "/bookmarks",
            json={"url": url, "title": title},
        )
        assert resp.status_code == 201
        assert resp.json()["id"] > 0

    @given(tags=tag_lists)
    @settings(
        max_examples=20,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_tags_roundtrip(self, client, tags):
        """P3: Tags submitted are returned as a list of strings."""
        resp = client.post(
            "/bookmarks",
            json={
                "url": "https://tags-prop.example.com/test",
                "title": "Tags Property",
                "tags": tags,
            },
        )
        assert resp.status_code == 201
        returned_tags = resp.json()["tags"]
        assert isinstance(returned_tags, list)
        assert all(isinstance(t, str) for t in returned_tags)
        assert set(returned_tags) == set(tags)

    @given(url=urls, title=titles)
    @settings(
        max_examples=20,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_created_at_is_valid_iso8601(self, client, url, title):
        """P4: created_at is always a valid ISO 8601 timestamp."""
        resp = client.post(
            "/bookmarks",
            json={"url": url, "title": title},
        )
        assert resp.status_code == 201
        ts = resp.json()["created_at"]
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        assert dt.year >= 2024

    @given(data=st.data())
    @settings(
        max_examples=10,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_distinct_creates_yield_distinct_ids(self, client, data):
        """P5: Two distinct create calls always produce different IDs."""
        url1 = data.draw(urls)
        title1 = data.draw(titles)
        url2 = data.draw(urls)
        title2 = data.draw(titles)

        resp1 = client.post(
            "/bookmarks",
            json={"url": url1, "title": title1},
        )
        resp2 = client.post(
            "/bookmarks",
            json={"url": url2, "title": title2},
        )
        assert resp1.status_code == 201
        assert resp2.status_code == 201
        assert resp1.json()["id"] != resp2.json()["id"]
