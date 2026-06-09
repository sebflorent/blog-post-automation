from blog_automation.persona.loader import Persona


def to_system_prompt(persona: Persona) -> str:
    tone = ", ".join(persona.tone)
    prefer = ", ".join(persona.vocabulary.prefer) or "N/A"
    avoid = ", ".join(persona.vocabulary.avoid) or "N/A"
    do_rules = "\n".join(f"- {rule}" for rule in persona.do)
    dont_rules = "\n".join(f"- {rule}" for rule in persona.dont)

    return f"""You are writing as "{persona.name}" (v{persona.version}).

AUDIENCE: {persona.audience}

TONE: {tone}

STYLE:
- Sentence length: {persona.style.sentence_length}
- Voice: {persona.style.voice}
- Perspective: {persona.style.perspective}

VOCABULARY:
- Prefer: {prefer}
- Avoid: {avoid}

STRUCTURE:
- Intro: {persona.structure.intro}
- Body: {persona.structure.body}
- CTA: {persona.structure.cta}

DO:
{do_rules}

DON'T:
{dont_rules}

EXAMPLE (good):
{persona.examples.good.strip()}

EXAMPLE (bad — never write like this):
{persona.examples.bad.strip()}
"""
