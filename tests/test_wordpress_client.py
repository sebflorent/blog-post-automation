import base64
import json

import httpx
import pytest

from blog_automation.config import SeoPlugin, Settings
from blog_automation.wordpress.client import WordPressClient, WordPressError
from blog_automation.wordpress.models import PostDraft, SeoMeta


@pytest.fixture
def settings() -> Settings:
    return Settings(
        WP_URL="https://blog.example.com",
        WP_USER="editor",
        WP_APP_PASSWORD="abcd efgh ijkl mnop",
        WP_SEO_PLUGIN="yoast",
    )


@pytest.fixture
def client(settings: Settings) -> WordPressClient:
    return WordPressClient(settings)


def test_verify_connection(client: WordPressClient, httpx_mock) -> None:
    httpx_mock.add_response(
        url="https://blog.example.com/wp-json/wp/v2/users/me",
        json={"id": 1, "name": "Editor", "roles": ["editor"]},
    )
    user = client.verify_connection()
    assert user["name"] == "Editor"
    assert user["roles"] == ["editor"]


def test_create_draft_basic(client: WordPressClient, httpx_mock) -> None:
    httpx_mock.add_response(
        method="POST",
        url="https://blog.example.com/wp-json/wp/v2/posts",
        json={
            "id": 42,
            "title": {"rendered": "Test Post"},
            "status": "draft",
            "link": "https://blog.example.com/?p=42",
        },
    )

    post = PostDraft(title="Test Post", content="<p>Hello world</p>")
    result = client.create_draft(post)

    assert result.id == 42
    assert result.status == "draft"
    assert "post=42" in result.edit_url

    request = httpx_mock.get_request(method="POST", url="https://blog.example.com/wp-json/wp/v2/posts")
    body = json.loads(request.content)
    assert body["status"] == "draft"
    assert body["title"] == "Test Post"


def test_create_draft_with_yoast_seo(client: WordPressClient, httpx_mock) -> None:
    httpx_mock.add_response(
        method="POST",
        url="https://blog.example.com/wp-json/wp/v2/posts",
        json={"id": 43, "title": {"rendered": "SEO Post"}, "status": "draft", "link": ""},
    )

    post = PostDraft(
        title="SEO Post",
        content="<p>Content</p>",
        seo=SeoMeta(
            meta_title="SEO Title",
            meta_description="SEO Description",
            focus_keyword="apartments",
        ),
    )
    client.create_draft(post)

    request = httpx_mock.get_request(method="POST", url="https://blog.example.com/wp-json/wp/v2/posts")
    body = json.loads(request.content)
    assert body["meta"]["_yoast_wpseo_title"] == "SEO Title"
    assert body["meta"]["_yoast_wpseo_metadesc"] == "SEO Description"
    assert body["meta"]["_yoast_wpseo_focuskw"] == "apartments"


def test_create_draft_with_rankmath_seo(settings: Settings, httpx_mock) -> None:
    settings_rankmath = Settings(
        WP_URL="https://blog.example.com",
        WP_USER="editor",
        WP_APP_PASSWORD="abcd efgh ijkl mnop",
        WP_SEO_PLUGIN="rankmath",
    )
    httpx_mock.add_response(
        method="POST",
        url="https://blog.example.com/wp-json/wp/v2/posts",
        json={"id": 44, "title": {"rendered": "RM Post"}, "status": "draft", "link": ""},
    )

    with WordPressClient(settings_rankmath) as client:
        post = PostDraft(
            title="RM Post",
            content="<p>Content</p>",
            seo=SeoMeta(meta_title="RM Title", meta_description="RM Desc"),
        )
        client.create_draft(post)

    request = httpx_mock.get_request(method="POST", url="https://blog.example.com/wp-json/wp/v2/posts")
    body = json.loads(request.content)
    assert body["meta"]["rank_math_title"] == "RM Title"
    assert body["meta"]["rank_math_description"] == "RM Desc"


def test_auth_header(settings: Settings, httpx_mock) -> None:
    httpx_mock.add_response(
        url="https://blog.example.com/wp-json/wp/v2/users/me",
        json={"id": 1, "name": "Editor", "roles": ["editor"]},
    )

    with WordPressClient(settings) as client:
        client.verify_connection()

    request = httpx_mock.get_request()
    expected = base64.b64encode(b"editor:abcd efgh ijkl mnop").decode()
    assert request.headers["Authorization"] == f"Basic {expected}"


def test_api_error_401(settings: Settings, httpx_mock) -> None:
    httpx_mock.add_response(
        url="https://blog.example.com/wp-json/wp/v2/users/me",
        status_code=401,
        json={"message": "Invalid credentials"},
    )

    with WordPressClient(settings) as client:
        with pytest.raises(WordPressError) as exc_info:
            client.verify_connection()

    assert exc_info.value.status_code == 401
    assert "edit_posts" in str(exc_info.value)
