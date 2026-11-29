"""Distribution smoke checks."""

from importlib.metadata import version

import dynamic_agent_adapters


def test_installed_distribution_is_importable():
    assert dynamic_agent_adapters.__doc__
    assert version("dynamic-agent-adapters") == "0.1.0"
