from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field

from criticat.models.config.environment import settings


class JokeMode(str, Enum):
    """Enum for the different joke modes."""

    NONE = "none"
    DEFAULT = "default"
    CHAOTIC = "chaotic"


class ReviewConfig(BaseModel):
    pdf_path: str = Field(description="Path to the PDF file to review")
    joke_mode: JokeMode = Field(
        default=JokeMode.DEFAULT, description="Mode for injecting cat jokes"
    )
    reports_dir: Path = Field(
        default_factory=lambda: settings.reports_dir,
        description="Folder where the JSON report is written",
    )
