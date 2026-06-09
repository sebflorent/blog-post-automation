from pydantic import BaseModel, Field


class SeoMeta(BaseModel):
    meta_title: str | None = None
    meta_description: str | None = None
    focus_keyword: str | None = None


class PostDraft(BaseModel):
    title: str
    content: str
    excerpt: str | None = None
    categories: list[int] = Field(default_factory=list)
    tags: list[int] = Field(default_factory=list)
    seo: SeoMeta = Field(default_factory=SeoMeta)
    status: str = "draft"


class PostResult(BaseModel):
    id: int
    title: str
    status: str
    link: str
    edit_url: str
