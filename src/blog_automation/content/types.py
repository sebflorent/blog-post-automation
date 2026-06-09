from enum import Enum

from pydantic import BaseModel, Field


class ContentType(str, Enum):
    NEWS_STORY = "news_story"
    SEO_EVERGREEN = "seo_evergreen"
    CAMPAIGN = "campaign"
    DATA_STORY = "data_story"


class SeoRequirements(BaseModel):
    primary_keyword: str = ""
    secondary_keywords: list[str] = Field(default_factory=list)


class ContentTypeConfig(BaseModel):
    content_type: ContentType
    label: str
    description: str
    trigger: str
    target_word_count: tuple[int, int]
    required_sections: list[str]
    faq_count: tuple[int, int]
    freshness: str
    seo_requirements: SeoRequirements = Field(default_factory=SeoRequirements)


CONTENT_TYPE_CONFIGS: dict[ContentType, ContentTypeConfig] = {
    ContentType.NEWS_STORY: ContentTypeConfig(
        content_type=ContentType.NEWS_STORY,
        label="News Story",
        description="Timely article responding to fresh media coverage",
        trigger="Fresh media coverage",
        target_word_count=(600, 1000),
        required_sections=["intro", "context", "impact", "what_it_means", "cta"],
        faq_count=(2, 4),
        freshness="high",
    ),
    ContentType.SEO_EVERGREEN: ContentTypeConfig(
        content_type=ContentType.SEO_EVERGREEN,
        label="SEO Evergreen",
        description="Long-form guide targeting a keyword cluster",
        trigger="Topic/keyword cluster opportunity",
        target_word_count=(1200, 2500),
        required_sections=["intro", "overview", "sections", "tips", "faq", "cta"],
        faq_count=(4, 8),
        freshness="low",
    ),
    ContentType.CAMPAIGN: ContentTypeConfig(
        content_type=ContentType.CAMPAIGN,
        label="Campaign",
        description="Marketing-aligned post supporting a campaign priority",
        trigger="Campaign priority",
        target_word_count=(800, 1500),
        required_sections=["intro", "campaign_context", "benefits", "cta"],
        faq_count=(2, 5),
        freshness="medium",
    ),
    ContentType.DATA_STORY: ContentTypeConfig(
        content_type=ContentType.DATA_STORY,
        label="Data Story",
        description="Data-driven narrative with charts and insights",
        trigger="GM/internal data release",
        target_word_count=(1000, 2000),
        required_sections=["intro", "key_findings", "data_analysis", "implications", "cta"],
        faq_count=(3, 6),
        freshness="medium",
    ),
}


def get_content_type_config(content_type: ContentType) -> ContentTypeConfig:
    return CONTENT_TYPE_CONFIGS[content_type]
