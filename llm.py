import re

from groq import Groq
from config import GROQ_API_KEY

_client = Groq(api_key=GROQ_API_KEY)


class EmptyReply(Exception):
    """Model ne khaali reply diya (aksar reasoning mein tokens khatam ho jaate hain)."""


def _call(model, messages, temperature, max_tokens):
    kwargs = dict(model=model, messages=messages, temperature=temperature, max_tokens=max_tokens)
    if "gpt-oss" in model:
        # gpt-oss reasoning model hai: low effort rakho taaki tokens sochne mein khatam na ho jaayein
        kwargs["extra_body"] = {"reasoning_effort": "low"}
    choice = _client.chat.completions.create(**kwargs).choices[0]
    text = choice.message.content or ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)  # qwen jaise models <think> block bhejte hain
    return text.strip(), choice.finish_reason


def chat(model: str, messages: list, temperature: float = 0.3, max_tokens: int = 1024) -> str:
    """Ek hi jagah se saari Groq calls. Khaali reply aaye to 4x tokens ke saath ek baar retry."""
    text, reason = _call(model, messages, temperature, max_tokens)
    if not text:
        text, reason = _call(model, messages, temperature, max_tokens * 4)
    if not text:
        raise EmptyReply(f"{model} ne empty reply diya (finish_reason={reason})")
    return text


_available = None


def pick_model(candidates: list) -> str:
    """Candidates mein se pehla model jo tumhari Groq key pe available ho. Koi nahi mila to aakhri."""
    global _available
    if _available is None:
        try:
            _available = {m.id for m in _client.models.list().data}
        except Exception:
            _available = set()
    for name in candidates:
        if name in _available:
            return name
    return candidates[-1]
