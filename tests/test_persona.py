from blog_automation.persona.loader import load_persona
from blog_automation.persona.prompt import to_system_prompt


def test_load_default_persona() -> None:
    persona = load_persona()
    assert persona.name == "The Impossible Life Voice"
    assert persona.version == "1.0"
    assert len(persona.tone) > 0
    assert len(persona.do) > 0
    assert len(persona.dont) > 0
    assert "principles" in persona.vocabulary.prefer


def test_to_system_prompt() -> None:
    persona = load_persona()
    prompt = to_system_prompt(persona)

    assert "The Impossible Life Voice" in prompt
    assert "AUDIENCE:" in prompt
    assert "DON'T:" in prompt
    assert persona.examples.good.strip() in prompt
    assert persona.examples.bad.strip() in prompt
