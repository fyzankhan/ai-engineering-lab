import hashlib
import json


def content_fingerprint(post) -> str:
    payload = {
        "title": post.title,
        "slug": post.slug,
        "excerpt": post.excerpt,
        "content": post.content,
        "category_id": str(post.category_id),
        "category_name": post.category.name if post.category else None,
    }
    serialized = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
