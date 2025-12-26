import hashlib
import json


def build_cache_key(request: dict) -> str:
    normalized = {
        "messages": [m.model_dump() for m in request.messages],
        "model_hint": request.model_hint,
        "max_tokens": request.max_tokens,
    }

    raw = json.dumps(normalized, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()