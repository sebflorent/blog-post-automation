from pydantic import BaseModel, Field

from blog_automation.wordpress.models import PostDraft, SeoMeta


class FaqItem(BaseModel):
    question: str
    answer: str


class OutputSeo(BaseModel):
    meta_title: str
    meta_description: str
    focus_keyword: str = ""


class ContentOutput(BaseModel):
    title: str
    content_html: str
    excerpt: str = ""
    faqs: list[FaqItem] = Field(default_factory=list)
    seo: OutputSeo


def _render_faqs_html(faqs: list[FaqItem]) -> str:
    if not faqs:
        return ""

    items = "\n".join(
        f"<h3>{faq.question}</h3>\n<p>{faq.answer}</p>" for faq in faqs
    )
    return f'<section class="faq">\n<h2>Frequently Asked Questions</h2>\n{items}\n</section>'


def output_to_post_draft(output: ContentOutput) -> PostDraft:
    content = output.content_html
    faq_html = _render_faqs_html(output.faqs)
    if faq_html:
        content = f"{content}\n\n{faq_html}"

    return PostDraft(
        title=output.title,
        content=content,
        excerpt=output.excerpt or None,
        seo=SeoMeta(
            meta_title=output.seo.meta_title,
            meta_description=output.seo.meta_description,
            focus_keyword=output.seo.focus_keyword or None,
        ),
    )
