"""Portable model selection for one invocation."""

from dataclasses import dataclass
from enum import StrEnum
from typing import cast


class ModelTier(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ModelEffort(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class ModelSettings:
    tier: ModelTier = ModelTier.MEDIUM
    effort: ModelEffort = ModelEffort.MEDIUM

    def __post_init__(self) -> None:
        if not isinstance(cast(object, self.tier), ModelTier):
            raise TypeError("ModelSettings.tier must be a ModelTier")
        if not isinstance(cast(object, self.effort), ModelEffort):
            raise TypeError("ModelSettings.effort must be a ModelEffort")
