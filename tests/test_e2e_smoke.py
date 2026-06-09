"""End-to-end smoke test: brief → ContentOutput → PostDraft → WordPress API."""

import json

import httpx
import pytest

from blog_automation.config import Settings
from blog_automation.content.brief import load_brief
from blog_automation.content.output_schema import ContentOutput, FaqItem, OutputSeo, output_to_post_draft
from blog_automation.wordpress.client import WordPressClient


@pytest.fixture
def sample_brief_path(tmp_path):
    brief = tmp_path / "brief.yaml"
    brief.write_text(
        "content_type: news_story\n"
        "topic: Zurich rental prices rise in Q1 2026\n"
        "angle: What renters should know about district-level changes\n"
        "primary_keyword: zurich rent prices\n"
        "source_urls:\n"
        "  - https://example.com/news/zurich-rents\n"
        "persona_version: '1.0'\n"
    )
    return brief


@pytest.fixture
def sample_content_path(tmp_path):
    content = tmp_path / "article.html"
    content.write_text(
        "<h2>Market Overview</h2>\n"
        "<p>Average rents in Zurich rose 3.2% in Q1 2026, according to SMG data.</p>\n"
        "<h2>What This Means for Renters</h2>\n"
        "<p>District 4 remains one of the more affordable options.</p>"
    )
    return content


def test_e2e_brief_to_post_draft(sample_brief_path, sample_content_path) -> None:
    brief = load_brief(sample_brief_path)
    assert brief.validate_against_config() == []

    content_html = sample_content_path.read_text()
    output = ContentOutput(
        title=brief.topic,
        content_html=content_html,
        excerpt=brief.angle,
        faqs=[
            FaqItem(
                question="Are Zurich rents still rising?",
                answer="Yes, average rents rose 3.2% in Q1 2026.",
            ),
        ],
        seo=OutputSeo(
            meta_title=brief.topic,
            meta_description=brief.angle,
            focus_keyword=brief.primary_keyword,
        ),
    )

    draft = output_to_post_draft(output)

    assert draft.title == "Zurich rental prices rise in Q1 2026"
    assert draft.status == "draft"
    assert "Frequently Asked Questions" in draft.content
    assert draft.seo.meta_title == brief.topic
    assert draft.seo.focus_keyword == "zurich rent prices"


def test_e2e_brief_to_wordpress(sample_brief_path, sample_content_path, httpx_mock) -> None:
    settings = Settings(
        WP_URL="https://blog.example.com",
        WP_USER="editor",
        WP_APP_PASSWORD="test-password",
        WP_SEO_PLUGIN="yoast",
    )

    httpx_mock.add_response(
        method="POST",
        url="https://blog.example.com/wp-json/wp/v2/posts",
        json={
            "id": 99,
            "title": {"rendered": "Zurich rental prices rise in Q1 2026"},
            "status": "draft",
            "link": "https://blog.example.com/?p=99",
        },
    )

    brief = load_brief(sample_brief_path)
    output = ContentOutput(
        title=brief.topic,
        content_html=sample_content_path.read_text(),
        seo=OutputSeo(
            meta_title=brief.topic,
            meta_description=brief.angle,
            focus_keyword=brief.primary_keyword,
        ),
    )
    draft = output_to_post_draft(output)

    with WordPressClient(settings) as client:
        result = client.create_draft(draft)

    assert result.id == 99
    assert result.status == "draft"
    assert "post=99" in result.edit_url

    request = httpx_mock.get_request(method="POST", url="https://blog.example.com/wp-json/wp/v2/posts")
    body = json.loads(request.content)
    assert body["status"] == "draft"
    assert body["title"] == brief.topic
    assert body["meta"]["_yoast_wpseo_focuskw"] == "zurich rent prices"
