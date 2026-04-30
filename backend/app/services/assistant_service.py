from app.core.config import settings
from app.models.transaction import Transaction
from app.services.explanation_service import generate_explanation
from app.services.llm_service import LLMUnavailableError, generate_llm_answer
from app.services.message_service import generate_customer_messages
from app.services.report_service import generate_investigation_report


PROMPT_HINTS = {
    "why": "explain",
    "flag": "explain",
    "summarize": "summary",
    "compare": "compare",
    "investigation": "report",
    "note": "report",
    "customer": "message",
    "verification": "message",
    "message": "message",
}


def _detect_intent(question: str) -> str:
    lowered = question.lower()
    for keyword, intent in PROMPT_HINTS.items():
        if keyword in lowered:
            return intent
    return "explain"


def _answer_rule_based(*, question: str, explanation: dict, transaction: Transaction) -> str:
    intent = _detect_intent(question)
    if intent == "summary":
        return (
            f"Anomaly score is {explanation['anomaly_score']} ({explanation['severity']}). "
            f"Top signals: {'; '.join(explanation['top_reasons'])}."
        )
    if intent == "compare":
        amount = explanation["signals_observed"].get("transaction_amount")
        avg = explanation["signals_observed"].get("avg_transaction_amount_30d")
        tx_1h = explanation["signals_observed"].get("transactions_last_1_hour")
        return (
            "Comparison with behavioural baseline: "
            f"transaction_amount={amount}, avg_transaction_amount_30d={avg}, "
            f"transactions_last_1_hour={tx_1h}. "
            f"Interpretation: {explanation['severity_rationale']}"
        )
    if intent == "report":
        report = generate_investigation_report(transaction)
        return (
            f"Investigation note drafted. {report['analyst_review_summary']} "
            f"Recommended next steps: {' | '.join(report['recommended_next_steps'])}"
        )
    if intent == "message":
        messages = generate_customer_messages(transaction)
        return "Customer verification drafts prepared. " f"SMS: {messages['sms']}"
    return explanation["plain_english_explanation"]


def answer_question(transaction: Transaction, question: str) -> dict:
    explanation = generate_explanation(transaction)
    rule_based_answer = _answer_rule_based(question=question, explanation=explanation, transaction=transaction)

    engine = "rule-based"
    answer = rule_based_answer

    mode = settings.assistant_mode.strip().lower()
    if mode in {"llm", "hybrid"}:
        try:
            llm_answer = generate_llm_answer(
                transaction=transaction,
                question=question,
                explanation=explanation,
                deterministic_answer=rule_based_answer,
            )
            answer = llm_answer
            engine = f"llm:{settings.llm_provider}:{settings.ollama_model}"
        except LLMUnavailableError as exc:
            if mode == "llm":
                answer = f"{rule_based_answer}\n\n[LLM unavailable: {exc}. Rule-based fallback used.]"
            engine = "rule-based-fallback"

    supporting_signals = [
        f"engine={engine}",
        f"anomaly_score={explanation['anomaly_score']}",
        f"severity={explanation['severity']}",
    ] + explanation["top_reasons"]

    return {
        "transaction_id": transaction.transaction_id,
        "question": question,
        "answer": answer,
        "supporting_signals": supporting_signals,
    }
