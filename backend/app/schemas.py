from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


WritingStyle = Literal["专业严谨", "通俗易懂", "故事叙述", "轻松活泼", "深度分析"]


class ArticleCreate(BaseModel):
    topic: str = Field(min_length=2, max_length=120, description="文章主题")
    purpose: str = Field(default="知识分享", min_length=2, max_length=100, description="写作目的")
    audience: str = Field(default="普通读者", min_length=2, max_length=100, description="目标读者")
    style: WritingStyle = Field(default="通俗易懂", description="文章风格")
    target_length: int = Field(default=1200, ge=300, le=5000, description="目标字数")
    keywords: list[str] = Field(default_factory=list, max_length=10, description="关键词")
    outline: str | None = Field(default=None, max_length=2000, description="可选文章提纲")
    requirements: str | None = Field(default=None, max_length=1000, description="补充要求")

    @field_validator("topic", "purpose", "audience")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("内容不能为空")
        return value

    @field_validator("keywords")
    @classmethod
    def normalize_keywords(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(value.strip() for value in values if value.strip()))


class Article(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    abstract: str
    content: str
    outline: list[str]
    word_count: int
    provider: str
    request: ArticleCreate
    created_at: datetime


class ArticleList(BaseModel):
    items: list[Article]
    total: int
    skip: int
    limit: int


class HealthStatus(BaseModel):
    status: Literal["ok"]
    service: str
    ai_mode: str


class ErrorDetail(BaseModel):
    code: str
    message: str
