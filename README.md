# Blog Post Automation

Automated blog post creation pipeline: WordPress draft publishing, persona-driven tone, and content-type briefs.

## Prerequisites (WordPress)

1. Self-hosted WordPress with REST API enabled (default).
2. Create an **Application Password** for a user with `edit_posts` capability:
   - WordPress Admin → Users → Profile → Application Passwords
3. Optional: Yoast SEO or Rank Math for meta title/description support.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your WordPress credentials
```

## Usage

### WordPress

```bash
# Verify credentials
blog-automation wp test

# Create a draft post
blog-automation wp draft \
  --title "My Article Title" \
  --content-file article.html \
  --meta-title "SEO Title" \
  --meta-desc "SEO description for search engines"
```

### Persona

```bash
blog-automation persona show
blog-automation persona validate
```

### Briefs

```bash
blog-automation brief validate briefs/my-brief.yaml
blog-automation brief to-draft briefs/my-brief.yaml --content-file article.html
blog-automation brief to-draft briefs/my-brief.yaml --content-file article.html --post
```

## Project structure

```
src/blog_automation/
  wordpress/   # REST API client
  persona/     # Tone, style, voice config
  content/     # Content types, briefs, output schema
```

## Safety

- All posts are created with `status=draft` — never auto-published.
- Secrets live in `.env` only (never committed).
