import base64

import httpx

from blog_automation.config import SeoPlugin, Settings
from blog_automation.wordpress.models import PostDraft, PostResult


class WordPressError(Exception):
    """Raised when the WordPress REST API returns an error."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        super().__init__(f"WordPress API error {status_code}: {message}")


class WordPressClient:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._client = httpx.Client(
            base_url=settings.wp_api_url,
            headers={"Authorization": self._auth_header()},
            timeout=30.0,
        )

    def _auth_header(self) -> str:
        credentials = f"{self._settings.wp_user}:{self._settings.wp_app_password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"

    def _handle_response(self, response: httpx.Response) -> dict:
        if response.is_success:
            return response.json()

        try:
            body = response.json()
            message = body.get("message", response.text)
        except Exception:
            message = response.text

        if response.status_code in (401, 403):
            message = (
                f"{message} — Check WP_USER, WP_APP_PASSWORD, and that the user "
                "has edit_posts capability."
            )

        raise WordPressError(response.status_code, message)

    def verify_connection(self) -> dict:
        response = self._client.get("/users/me")
        return self._handle_response(response)

    def _build_seo_meta(self, post: PostDraft) -> dict:
        meta: dict[str, str] = {}
        seo = post.seo

        if self._settings.wp_seo_plugin == SeoPlugin.YOAST:
            if seo.meta_title:
                meta["_yoast_wpseo_title"] = seo.meta_title
            if seo.meta_description:
                meta["_yoast_wpseo_metadesc"] = seo.meta_description
            if seo.focus_keyword:
                meta["_yoast_wpseo_focuskw"] = seo.focus_keyword
        elif self._settings.wp_seo_plugin == SeoPlugin.RANKMATH:
            if seo.meta_title:
                meta["rank_math_title"] = seo.meta_title
            if seo.meta_description:
                meta["rank_math_description"] = seo.meta_description
            if seo.focus_keyword:
                meta["rank_math_focus_keyword"] = seo.focus_keyword

        return meta

    def create_draft(self, post: PostDraft) -> PostResult:
        payload: dict = {
            "title": post.title,
            "content": post.content,
            "status": "draft",
        }

        if post.excerpt:
            payload["excerpt"] = post.excerpt
        if post.categories:
            payload["categories"] = post.categories
        if post.tags:
            payload["tags"] = post.tags

        seo_meta = self._build_seo_meta(post)
        if seo_meta:
            payload["meta"] = seo_meta

        response = self._client.post("/posts", json=payload)
        data = self._handle_response(response)

        post_id = data["id"]
        edit_url = (
            f"{self._settings.wp_base_url}/wp-admin/post.php"
            f"?post={post_id}&action=edit"
        )

        return PostResult(
            id=post_id,
            title=data.get("title", {}).get("rendered", post.title),
            status=data.get("status", "draft"),
            link=data.get("link", ""),
            edit_url=edit_url,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "WordPressClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
