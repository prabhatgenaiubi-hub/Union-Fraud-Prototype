from pydantic import BaseModel, Field


class AssistantExplainRequest(BaseModel):
    transaction_id: str = Field(min_length=1)
    question: str = Field(min_length=3, max_length=1000)


class AssistantExplainResponse(BaseModel):
    transaction_id: str
    question: str
    answer: str
    supporting_signals: list[str]
