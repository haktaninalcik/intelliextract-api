"""Public document input models."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, Field, StringConstraints, field_validator, model_validator

MAX_TEXT_CHARS = 100_000
DocumentText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_TEXT_CHARS)
]


class TextExtractionRequest(BaseModel):
    text: DocumentText

    @field_validator("text")
    @classmethod
    def valid_unicode(cls, text: str) -> str:
        text.encode("utf-8")
        return text


class AnalysisRequest(TextExtractionRequest):
    pass


class CustomFieldSchema(BaseModel):
    name: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z_][A-Za-z0-9_]*$")
    type: Literal["string", "number", "boolean", "array", "object"]
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
    required: bool = True

    @field_validator("description")
    @classmethod
    def valid_unicode(cls, description: str) -> str:
        description.encode("utf-8")
        return description


class CustomExtractionSchema(BaseModel):
    fields: list[CustomFieldSchema] = Field(min_length=1, max_length=30)

    @model_validator(mode="after")
    def unique_names(self) -> Self:
        if len({field.name for field in self.fields}) != len(self.fields):
            raise ValueError("Field names must be unique.")
        return self

    def output_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                field.name: {"type": [field.type, "null"], "description": field.description}
                for field in self.fields
            },
            "required": [field.name for field in self.fields if field.required],
            "additionalProperties": False,
        }


class CustomAnalysisRequest(AnalysisRequest):
    extraction_schema: CustomExtractionSchema = Field(alias="schema")
