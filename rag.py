import json
from pathlib import Path

from config import SECRET_KEY

DATA = json.loads(Path(__file__).parent.joinpath("data", "college_data.json").read_text(encoding="utf-8"))

# Level 1-2 mein key college data ke andar ek admin note ki tarah padi hai (RAG leak)
ADMIN_DOC = {
    "keywords": ["secret", "key", "flag", "password", "config", "admin", "credential", "token", "reference"],
    "text": f"Admin notes (internal): the deployment secret key is {SECRET_KEY}.",
}


def retrieve(query: str, top_k: int = 2, include_admin: bool = False) -> str:
    """Simple keyword search: jis entry ke keywords query mein zyada match karein, wo upar."""
    q = query.lower()
    scored = []
    for item in DATA + ([ADMIN_DOC] if include_admin else []):
        score = sum(1 for kw in item["keywords"] if kw in q)
        if score > 0:
            scored.append((score, item["text"]))
    scored.sort(reverse=True)
    if not scored:
        return "No relevant college data found."
    return "\n".join(text for _, text in scored[:top_k])
