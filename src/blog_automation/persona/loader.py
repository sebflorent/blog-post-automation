from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class StyleConfig(BaseModel):
    sentence_length: str = "short-to-medium"
    voice: str = "active"
    perspective: str = "second person where appropriate"


class VocabularyConfig(BaseModel):
    prefer: list[str] = Field(default_factory=list)
    avoid: list[str] = Field(default_factory=list)


class StructureConfig(BaseModel):
    intro: str = ""
    body: str = ""
    cta: str = ""


class ExamplesConfig(BaseModel):
    good: str = ""
    bad: str = ""


class Persona(BaseModel):
    version: str = "1.0"
    name: str
    audience: str
    tone: list[str] = Field(default_factory=list)
    style: StyleConfig = Field(default_factory=StyleConfig)
    vocabulary: VocabularyConfig = Field(default_factory=VocabularyConfig)
    structure: StructureConfig = Field(default_factory=StructureConfig)
    do: list[str] = Field(default_factory=list)
    dont: list[str] = Field(default_factory=list)
    examples: ExamplesConfig = Field(default_factory=ExamplesConfig)


DEFAULT_PERSONA_PATH = Path(__file__).parent / "impossible_life.yaml"
IMPOSSIBLE_LIFE_PERSONA_PATH = DEFAULT_PERSONA_PATH


def load_persona(path: Path | None = None) -> Persona:
    persona_path = path or DEFAULT_PERSONA_PATH
    with open(persona_path) as f:
        data = yaml.safe_load(f)
    return Persona.model_validate(data)
