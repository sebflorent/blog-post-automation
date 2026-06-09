from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

from blog_automation.content.types import ContentType, get_content_type_config


class Brief(BaseModel):
    content_type: ContentType
    topic: str
    angle: str = ""
    primary_keyword: str = ""
    secondary_keywords: list[str] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)
    campaign_name: str = ""
    deadline: date | None = None
    target_languages: list[str] = Field(default_factory=lambda: ["en"])
    persona_version: str = "1.0"
    notes: str = ""

    @field_validator("topic")
    @classmethod
    def topic_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("topic must not be empty")
        return v.strip()

    def validate_against_config(self) -> list[str]:
        """Return a list of validation warnings (empty = valid)."""
        warnings: list[str] = []
        config = get_content_type_config(self.content_type)

        if not self.primary_keyword and config.content_type in (
            ContentType.SEO_EVERGREEN,
            ContentType.CAMPAIGN,
        ):
            warnings.append(
                f"primary_keyword is recommended for {config.label} content"
            )

        if self.content_type == ContentType.CAMPAIGN and not self.campaign_name:
            warnings.append("campaign_name is recommended for campaign content")

        if self.content_type == ContentType.NEWS_STORY and not self.source_urls:
            warnings.append("source_urls are recommended for news story content")

        if self.content_type == ContentType.DATA_STORY and not self.notes:
            warnings.append(
                "notes should describe the data source for data story content"
            )

        return warnings


def load_brief(path: Path) -> Brief:
    with open(path) as f:
        data = yaml.safe_load(f)
    return Brief.model_validate(data)
