import os
from pydantic import BaseModel, Field
from typing import Any, Optional

from langchain_core.runnables import RunnableConfig


class Configuration(BaseModel):
    """The configuration for the agent."""

    model: str = Field(
        # default="gpt-4o",
        default="gemini-2.5-flash",
        metadata={
            "description": "The name of the language model."
        },
    )
    model_pro: str = Field(
        # default="gpt-4o",
        default="gemini-2.5-pro",
        metadata={
            "description": "The name of the language model (Pro)."
        },
    )
    model_provider: str = Field(
        # default="openai",
        default="google_vertexai",
        metadata={
            "description": "The name of the language model provider."
        },
    )
    max_messages_count: int = Field(
        default=4,
        metadata={
            "description": "The maximum number of chat context messages."
        },
    )
    callbacks: list[Any] = Field(
        default=[],
        metadata={
            "description": "Callbacks"
        },
    )

    @classmethod
    def from_runnable_config(
        cls, config: Optional[RunnableConfig] = None
    ) -> "Configuration":
        """Create a Configuration instance from a RunnableConfig."""
        configurable = (
            config["configurable"] if config and "configurable" in config else {}
        )

        # Get raw values from environment or config
        raw_values: dict[str, Any] = {
            name: os.environ.get(name.upper(), configurable.get(name))
            for name in cls.model_fields.keys()
        }

        # Filter out None values
        values = {k: v for k, v in raw_values.items() if v is not None}

        return cls(**values)
