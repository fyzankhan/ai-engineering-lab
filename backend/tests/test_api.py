import asyncio
from uuid import uuid4
from unittest.mock import patch

import httpx


def request(app, method: str, path: str, **kwargs) -> httpx.Response:
    async def run():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.request(method, path, **kwargs)
    return asyncio.run(run())


def create_category(app, name="Engineering"):
    response = request(app, "POST", "/api/v1/naive-rag/categories", json={"name": name, "description": "Articles"})
    assert response.status_code == 201
    return response.json()


def create_post(app, category_id, title="RAG Basics"):
    response = request(app, "POST", "/api/v1/naive-rag/posts", json={"category_id": category_id, "title": title, "content": "# Content"})
    assert response.status_code == 201
    return response.json()


def test_foundation_endpoints(client):
    assert request(client, "GET", "/").status_code == 200
    assert request(client, "GET", "/api/v1/modules").status_code == 200
    assert request(client, "GET", "/api/v1/health").status_code == 200


def test_health_with_unavailable_database(client):
    with patch("app.api.health.check_database", side_effect=RuntimeError("offline")):
        response = request(client, "GET", "/api/v1/health")
    assert response.status_code == 503


def test_category_crud_and_slug_uniqueness(client):
    category = create_category(client)
    assert category["slug"] == "engineering"
    duplicate = request(client, "POST", "/api/v1/naive-rag/categories", json={"name": "Engineering"})
    assert duplicate.status_code == 409
    second = create_category(client, "Engineering Tools")
    assert second["slug"] == "engineering-tools"
    fetched = request(client, "GET", f"/api/v1/naive-rag/categories/{category['id']}")
    assert fetched.status_code == 200
    updated = request(client, "PATCH", f"/api/v1/naive-rag/categories/{category['id']}", json={"name": "Data Engineering"})
    assert updated.status_code == 200
    assert updated.json()["slug"] == "data-engineering"
    assert request(client, "DELETE", f"/api/v1/naive-rag/categories/{second['id']}").status_code == 204


def test_post_crud_relationship_and_reassignment(client):
    category = create_category(client)
    other = create_category(client, "AI")
    post = create_post(client, category["id"])
    assert post["status"] == "draft"
    assert post["category"]["id"] == category["id"]
    duplicate = create_post(client, category["id"], "RAG Basics")
    assert duplicate["slug"] == "rag-basics-2"
    reassigned = request(client, "PATCH", f"/api/v1/naive-rag/posts/{post['id']}", json={"category_id": other["id"], "title": "Updated RAG Basics"})
    assert reassigned.status_code == 200
    assert reassigned.json()["category"]["id"] == other["id"]
    assert reassigned.json()["slug"] == "updated-rag-basics"
    fetched = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}")
    assert fetched.json()["content"] == "# Content"
    assert request(client, "DELETE", f"/api/v1/naive-rag/posts/{post['id']}").status_code == 204


def test_post_validation_and_nonexistent_resources(client):
    category = create_category(client)
    invalid_category = request(client, "POST", "/api/v1/naive-rag/posts", json={"category_id": str(uuid4()), "title": "Test", "content": "Body"})
    assert invalid_category.status_code == 404
    invalid_body = request(client, "POST", "/api/v1/naive-rag/posts", json={"category_id": category["id"], "title": " ", "content": "Body"})
    assert invalid_body.status_code == 422
    protected_field = request(client, "POST", "/api/v1/naive-rag/posts", json={"category_id": category["id"], "title": "Test", "content": "Body", "status": "published"})
    assert protected_field.status_code == 422
    missing = str(uuid4())
    assert request(client, "GET", f"/api/v1/naive-rag/categories/{missing}").status_code == 404
    assert request(client, "PATCH", f"/api/v1/naive-rag/posts/{missing}", json={"content": "new"}).status_code == 404


def test_category_delete_restriction_and_post_filters(client):
    category = create_category(client)
    other = create_category(client, "Research")
    create_post(client, category["id"], "Searchable Article")
    create_post(client, other["id"], "Other Article")
    blocked = request(client, "DELETE", f"/api/v1/naive-rag/categories/{category['id']}")
    assert blocked.status_code == 409
    filtered = request(client, "GET", "/api/v1/naive-rag/posts", params={"category_id": category["id"], "search": "Searchable", "page_size": 1})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert len(filtered.json()["items"]) == 1
    status_filtered = request(client, "GET", "/api/v1/naive-rag/posts", params={"status": "draft"})
    assert status_filtered.json()["total"] == 2
    paged = request(client, "GET", "/api/v1/naive-rag/categories", params={"page": 2, "page_size": 1})
    assert paged.json()["page"] == 2
    assert len(paged.json()["items"]) == 1


def test_publish_unpublish_is_idempotent_and_tracks_timestamp(client):
    category = create_category(client)
    post = create_post(client, category["id"], "Publishable")
    published = request(client, "POST", f"/api/v1/naive-rag/posts/{post['id']}/publish")
    assert published.status_code == 200
    assert published.json()["status"] == "published"
    assert published.json()["published_at"] is not None
    published_again = request(client, "POST", f"/api/v1/naive-rag/posts/{post['id']}/publish")
    assert published_again.status_code == 200
    assert published_again.json()["published_at"] == published.json()["published_at"]
    unpublished = request(client, "POST", f"/api/v1/naive-rag/posts/{post['id']}/unpublish")
    assert unpublished.json()["status"] == "draft"
    assert unpublished.json()["published_at"] is None
    unpublished_again = request(client, "POST", f"/api/v1/naive-rag/posts/{post['id']}/unpublish")
    assert unpublished_again.status_code == 200
    assert unpublished_again.json()["status"] == "draft"


def test_public_blog_exposes_only_published_posts(client):
    category = create_category(client)
    other = create_category(client, "Research")
    draft = create_post(client, category["id"], "Draft Only")
    published = create_post(client, category["id"], "Public Searchable")
    other_published = create_post(client, other["id"], "Other Public")
    request(client, "POST", f"/api/v1/naive-rag/posts/{published['id']}/publish")
    request(client, "POST", f"/api/v1/naive-rag/posts/{other_published['id']}/publish")
    public = request(client, "GET", "/api/v1/naive-rag/blog/posts")
    assert public.status_code == 200
    assert public.json()["total"] == 2
    assert all(item["status"] == "published" for item in public.json()["items"])
    by_slug = request(client, "GET", f"/api/v1/naive-rag/blog/posts/{published['slug']}")
    assert by_slug.status_code == 200
    assert by_slug.json()["category"]["id"] == category["id"]
    draft_public = request(client, "GET", f"/api/v1/naive-rag/blog/posts/{draft['slug']}")
    assert draft_public.status_code == 404
    filtered = request(client, "GET", "/api/v1/naive-rag/blog/posts", params={"category_id": category["id"], "search": "Searchable"})
    assert filtered.json()["total"] == 1
    categories = request(client, "GET", "/api/v1/naive-rag/blog/categories")
    assert categories.status_code == 200
    assert categories.json()["total"] == 2


def test_publish_missing_post_returns_not_found(client):
    missing = str(uuid4())
    assert request(client, "POST", f"/api/v1/naive-rag/posts/{missing}/publish").status_code == 404
    assert request(client, "POST", f"/api/v1/naive-rag/posts/{missing}/unpublish").status_code == 404

