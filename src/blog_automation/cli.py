import json
from pathlib import Path

import typer

from blog_automation.config import get_settings
from blog_automation.content.brief import load_brief
from blog_automation.content.output_schema import ContentOutput, OutputSeo, output_to_post_draft
from blog_automation.persona.loader import DEFAULT_PERSONA_PATH, load_persona
from blog_automation.persona.prompt import to_system_prompt
from blog_automation.wordpress.client import WordPressClient, WordPressError
from blog_automation.wordpress.models import PostDraft, SeoMeta

app = typer.Typer(help="Blog post automation pipeline")
wp_app = typer.Typer(help="WordPress draft publishing")
persona_app = typer.Typer(help="Persona configuration")
brief_app = typer.Typer(help="Content brief management")

app.add_typer(wp_app, name="wp")
app.add_typer(persona_app, name="persona")
app.add_typer(brief_app, name="brief")


@wp_app.command("test")
def wp_test() -> None:
    """Verify WordPress credentials and API access."""
    settings = get_settings()
    typer.echo(f"Connecting to {settings.wp_base_url}...")

    try:
        with WordPressClient(settings) as client:
            user = client.verify_connection()
    except WordPressError as e:
        typer.echo(f"Connection failed: {e}", err=True)
        raise typer.Exit(1) from e

    typer.echo("Connection successful!")
    typer.echo(f"  User: {user.get('name', 'unknown')} (ID: {user.get('id', '?')})")
    typer.echo(f"  Roles: {', '.join(user.get('roles', []))}")


@wp_app.command("draft")
def wp_draft(
    title: str = typer.Option(..., "--title", "-t", help="Post title"),
    content_file: Path = typer.Option(
        ..., "--content-file", "-f", help="Path to HTML content file"
    ),
    meta_title: str | None = typer.Option(None, "--meta-title", help="SEO meta title"),
    meta_desc: str | None = typer.Option(
        None, "--meta-desc", help="SEO meta description"
    ),
    focus_keyword: str | None = typer.Option(
        None, "--focus-keyword", help="SEO focus keyword"
    ),
    excerpt: str | None = typer.Option(None, "--excerpt", help="Post excerpt"),
) -> None:
    """Create a WordPress draft post."""
    if not content_file.exists():
        typer.echo(f"Content file not found: {content_file}", err=True)
        raise typer.Exit(1)

    content = content_file.read_text()
    post = PostDraft(
        title=title,
        content=content,
        excerpt=excerpt,
        seo=SeoMeta(
            meta_title=meta_title,
            meta_description=meta_desc,
            focus_keyword=focus_keyword,
        ),
    )

    settings = get_settings()
    try:
        with WordPressClient(settings) as client:
            result = client.create_draft(post)
    except WordPressError as e:
        typer.echo(f"Failed to create draft: {e}", err=True)
        raise typer.Exit(1) from e

    typer.echo("Draft created successfully!")
    typer.echo(f"  Post ID:  {result.id}")
    typer.echo(f"  Status:   {result.status}")
    typer.echo(f"  Edit URL: {result.edit_url}")
    if result.link:
        typer.echo(f"  Link:     {result.link}")


@persona_app.command("show")
def persona_show(
    file: Path | None = typer.Option(
        None, "--file", "-f", help="Path to persona YAML (default: built-in)"
    ),
) -> None:
    """Display the persona system prompt."""
    persona = load_persona(file)
    prompt = to_system_prompt(persona)
    typer.echo(f"=== {persona.name} (v{persona.version}) ===\n")
    typer.echo(prompt)


@persona_app.command("validate")
def persona_validate(
    file: Path | None = typer.Option(
        None, "--file", "-f", help="Path to persona YAML (default: built-in)"
    ),
) -> None:
    """Validate a persona YAML file."""
    path = file or DEFAULT_PERSONA_PATH
    try:
        persona = load_persona(path)
    except Exception as e:
        typer.echo(f"Validation failed: {e}", err=True)
        raise typer.Exit(1) from e

    typer.echo(f"Persona valid: {persona.name} (v{persona.version})")
    typer.echo(f"  Audience: {persona.audience}")
    typer.echo(f"  Tone rules: {len(persona.tone)}")
    typer.echo(f"  Do rules: {len(persona.do)}")
    typer.echo(f"  Don't rules: {len(persona.dont)}")


@brief_app.command("validate")
def brief_validate(
    file: Path = typer.Argument(..., help="Path to brief YAML file"),
) -> None:
    """Validate a content brief YAML file."""
    if not file.exists():
        typer.echo(f"Brief file not found: {file}", err=True)
        raise typer.Exit(1)

    try:
        brief = load_brief(file)
    except Exception as e:
        typer.echo(f"Validation failed: {e}", err=True)
        raise typer.Exit(1) from e

    warnings = brief.validate_against_config()
    typer.echo(f"Brief valid: {brief.content_type.value}")
    typer.echo(f"  Topic: {brief.topic}")
    typer.echo(f"  Persona version: {brief.persona_version}")

    if warnings:
        typer.echo("Warnings:")
        for w in warnings:
            typer.echo(f"  - {w}")


@brief_app.command("to-draft")
def brief_to_draft(
    file: Path = typer.Argument(..., help="Path to brief YAML file"),
    content_file: Path = typer.Option(
        ..., "--content-file", "-f", help="Path to HTML content file"
    ),
    title: str | None = typer.Option(None, "--title", "-t", help="Override post title"),
    meta_title: str | None = typer.Option(None, "--meta-title", help="SEO meta title"),
    meta_desc: str | None = typer.Option(None, "--meta-desc", help="SEO meta description"),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Print PostDraft JSON without posting"
    ),
    post: bool = typer.Option(
        False, "--post", help="Post the draft to WordPress"
    ),
) -> None:
    """Convert a brief + content file into a WordPress PostDraft."""
    if not file.exists():
        typer.echo(f"Brief file not found: {file}", err=True)
        raise typer.Exit(1)
    if not content_file.exists():
        typer.echo(f"Content file not found: {content_file}", err=True)
        raise typer.Exit(1)

    brief = load_brief(file)
    warnings = brief.validate_against_config()
    for w in warnings:
        typer.echo(f"Warning: {w}")

    content_html = content_file.read_text()
    post_title = title or brief.topic

    output = ContentOutput(
        title=post_title,
        content_html=content_html,
        seo=OutputSeo(
            meta_title=meta_title or post_title,
            meta_description=meta_desc or brief.angle or post_title,
            focus_keyword=brief.primary_keyword,
        ),
    )

    draft = output_to_post_draft(output)

    if dry_run or not post:
        typer.echo("PostDraft preview:")
        typer.echo(json.dumps(draft.model_dump(), indent=2))
        if not post:
            typer.echo("\nUse --post to publish to WordPress.")

    if post:
        settings = get_settings()
        try:
            with WordPressClient(settings) as client:
                result = client.create_draft(draft)
        except WordPressError as e:
            typer.echo(f"Failed to create draft: {e}", err=True)
            raise typer.Exit(1) from e

        typer.echo("Draft created from brief!")
        typer.echo(f"  Post ID:  {result.id}")
        typer.echo(f"  Edit URL: {result.edit_url}")


if __name__ == "__main__":
    app()
