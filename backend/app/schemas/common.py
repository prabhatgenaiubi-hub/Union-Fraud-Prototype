from pydantic import BaseModel, ConfigDict


class APIError(BaseModel):
    detail: str


class PaginatedResponse(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int


class MessageEnvelope(BaseModel):
    message: str


class ORMBaseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
