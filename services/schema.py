
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field



class ChatRequest(BaseModel):
    tenant_id: str = Field(min_length=1)
    conversation_id: str | None = None
    message: str = Field(min_length=1)


class KnowledgeDocument(BaseModel):
    external_id: str = Field(min_length=1)
    type: Literal["faq", "policy", "article"]
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    category: str | None = None
    tags: list[str] = Field(default_factory=list)
    language: str = "en"
    updated_at: datetime


class KnowledgeUploadRequest(BaseModel):
    schema_version: str = "1.0"
    tenant_id: str = Field(min_length=1)
    documents: list[KnowledgeDocument] = Field(min_length=1)

class KnowledgeSearchRequest(BaseModel):
    question: str = Field(min_length=1)
    limit: int = Field(default=3, ge=1, le=10)

class knowledgeRequest(BaseModel):
    tenant_id: str    
