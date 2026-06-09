from enum import Enum
from functools import lru_cache

from pydantic import Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class SeoPlugin(str, Enum):
    NONE = "none"
    YOAST = "yoast"
    RANKMATH = "rankmath"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    wp_url: HttpUrl = Field(validation_alias="WP_URL")
    wp_user: str = Field(validation_alias="WP_USER")
    wp_app_password: str = Field(validation_alias="WP_APP_PASSWORD")
    wp_seo_plugin: SeoPlugin = Field(
        default=SeoPlugin.NONE,
        validation_alias="WP_SEO_PLUGIN",
    )

    @property
    def wp_base_url(self) -> str:
        return str(self.wp_url).rstrip("/")

    @property
    def wp_api_url(self) -> str:
        return f"{self.wp_base_url}/wp-json/wp/v2"


@lru_cache
def get_settings() -> Settings:
    return Settings()
