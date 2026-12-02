"""Fake-backed adapters and explicit, currently unavailable LFM3 profiles."""

from dynamic_agent_adapters.lfm3.decision import LFM3DecisionAdapter, map_d1_answers
from dynamic_agent_adapters.lfm3.generation import (
    LFM3GenerationAdapter,
    match_generation_variant,
)

from dynamic_agent_adapters.lfm3.profiles import (
    LFM3_PROFILES,
    LFM3Profile,
    LFM3ProfileUnavailableError,
    get_lfm3_profile,
    require_available_profile,
)

__all__ = [
    "LFM3_PROFILES",
    "LFM3Profile",
    "LFM3ProfileUnavailableError",
    "LFM3GenerationAdapter",
    "LFM3DecisionAdapter",
    "get_lfm3_profile",
    "map_d1_answers",
    "match_generation_variant",
    "require_available_profile",
]
