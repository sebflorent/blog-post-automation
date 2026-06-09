from blog_automation.content.brief import Brief, load_brief
from blog_automation.content.output_schema import (
    ContentOutput,
    FaqItem,
    OutputSeo,
    output_to_post_draft,
)
from blog_automation.content.types import ContentType, get_content_type_config


def test_content_type_configs() -> None:
    for ct in ContentType:
        config = get_content_type_config(ct)
        assert config.content_type == ct
        assert config.target_word_count[0] < config.target_word_count[1]
        assert len(config.required_sections) > 0


def test_brief_validation_warnings() -> None:
    brief = Brief(content_type=ContentType.SEO_EVERGREEN, topic="Test topic")
    warnings = brief.validate_against_config()
    assert any("primary_keyword" in w for w in warnings)

    campaign_brief = Brief(content_type=ContentType.CAMPAIGN, topic="Campaign post")
    warnings = campaign_brief.validate_against_config()
    assert any("campaign_name" in w for w in warnings)


def test_output_to_post_draft_with_faqs() -> None:
    output = ContentOutput(
        title="Test Article",
        content_html="<p>Main content</p>",
        excerpt="Short excerpt",
        faqs=[
            FaqItem(question="What is this?", answer="A test article."),
            FaqItem(question="Why?", answer="For testing."),
        ],
        seo=OutputSeo(
            meta_title="Test Meta Title",
            meta_description="Test meta description",
            focus_keyword="test",
        ),
    )

    draft = output_to_post_draft(output)

    assert draft.title == "Test Article"
    assert draft.excerpt == "Short excerpt"
    assert draft.status == "draft"
    assert "<h2>Frequently Asked Questions</h2>" in draft.content
    assert "What is this?" in draft.content
    assert draft.seo.meta_title == "Test Meta Title"
    assert draft.seo.focus_keyword == "test"


def test_load_brief_from_template(tmp_path) -> None:
    brief_yaml = tmp_path / "brief.yaml"
    brief_yaml.write_text(
        "content_type: news_story\n"
        "topic: Swiss rental market update\n"
        "angle: Impact on Zurich renters\n"
        "source_urls:\n"
        "  - https://example.com/news\n"
    )
    brief = load_brief(brief_yaml)
    assert brief.content_type == ContentType.NEWS_STORY
    assert brief.topic == "Swiss rental market update"
    assert len(brief.source_urls) == 1
