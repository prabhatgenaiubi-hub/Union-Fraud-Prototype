from __future__ import annotations

import json
import socket
from urllib import error, request

from app.core.config import settings
from app.models.transaction import Transaction
from app.utils.serializers import transaction_to_payload


class LLMUnavailableError(RuntimeError):
    pass


SYSTEM_PROMPT = (
    "You are the Union Bank Fraud Intelligence Assistant. "
    "Use only the supplied transaction context and derived analytics signals. "
    "Do not invent fields or external facts. "
    "Provide concise, analyst-friendly answers suitable for fraud operations review."
)


def _normalize_base_url(base_url: str) -> str:
    return base_url.rstrip("/")


def _build_user_prompt(
    *,
    transaction: Transaction,
    question: str,
    explanation: dict,
    deterministic_answer: str,
) -> str:
    context_payload = {
        "transaction": transaction_to_payload(transaction),
        "derived_explanation": explanation,
        "deterministic_fallback_answer": deterministic_answer,
    }
    return (
        "Analyst question:\n"
        f"{question}\n\n"
        "Available context (JSON):\n"
        f"{json.dumps(context_payload, ensure_ascii=True)}\n\n"
        "Instructions:\n"
        "1) Answer using only this context.\n"
        "2) Be explicit about key risk drivers.\n"
        "3) Keep tone neutral and investigation-oriented.\n"
        "4) If asked for customer communication, keep it non-accusatory.\n"
    )


def _call_ollama_chat(*, user_prompt: str) -> str:
    url = f"{_normalize_base_url(settings.ollama_base_url)}/api/chat"
    payload = {
        "model": settings.ollama_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "options": {"temperature": 0.2},
    }
    data = json.dumps(payload).encode("utf-8")
    req = request.Request(
        url,
        method="POST",
        data=data,
        headers={"Content-Type": "application/json"},
    )

    try:
        with request.urlopen(req, timeout=settings.llm_timeout_seconds) as response:
            body = response.read().decode("utf-8")
            parsed = json.loads(body)
    except (error.URLError, socket.timeout, TimeoutError) as exc:
        raise LLMUnavailableError(f"Ollama request failed: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise LLMUnavailableError("Invalid JSON response from Ollama") from exc

    content = parsed.get("message", {}).get("content")
    if not content or not str(content).strip():
        raise LLMUnavailableError("Empty response from Ollama")
    return str(content).strip()


def generate_llm_answer(
    *,
    transaction: Transaction,
    question: str,
    explanation: dict,
    deterministic_answer: str,
) -> str:
    if not settings.llm_enabled:
        raise LLMUnavailableError("LLM is disabled by configuration")
    if settings.llm_provider.lower() != "ollama":
        raise LLMUnavailableError(f"Unsupported LLM provider: {settings.llm_provider}")

    user_prompt = _build_user_prompt(
        transaction=transaction,
        question=question,
        explanation=explanation,
        deterministic_answer=deterministic_answer,
    )
    return _call_ollama_chat(user_prompt=user_prompt)
