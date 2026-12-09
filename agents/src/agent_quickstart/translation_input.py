from pydantic import BaseModel, Field


class TranslationInput(BaseModel):
    """Input required by the translate tool."""

    target_language: str = Field(default="zh-tw", description="Language to translate the text into.")
    text: str = Field(description="Text to translate.")
