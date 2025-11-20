from __future__ import annotations

from dataclasses import dataclass, field
from typing import TypedDict, Dict

from langgraph.graph import add_messages
from typing_extensions import Annotated


class SharedState(TypedDict):
    messages: Annotated[list, add_messages]
