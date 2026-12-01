from __future__ import annotations

from importlib import import_module, metadata
from pathlib import Path


REQUIRED_DAR_EXPORTS = (
    "ModelCapabilityVariant",
    "ModelGenerationAdapterProtocol",
    "ModelDecisionAdapterProtocol",
    "ModelAdapterExecutionContext",
    "ModelInputPart",
    "ModelMediaInputReference",
    "ModelOutputPublisher",
    "ModelDecisionAnswer",
)


def test_installed_dar_distribution_exposes_public_multimodal_contracts() -> None:
    distribution = metadata.distribution("dynamic-agent-runner")
    module = import_module("dynamic_agent_runner")

    assert distribution.metadata["Name"] == "dynamic-agent-runner"
    assert distribution.version
    assert module.__all__
    missing_exports = tuple(
        name
        for name in REQUIRED_DAR_EXPORTS
        if name not in module.__all__ or not hasattr(module, name)
    )
    assert not missing_exports, (
        "installed DAR distribution is missing public exports: "
        f"{', '.join(missing_exports)}"
    )

    module_file = Path(module.__file__).resolve()
    distribution_files = distribution.files or ()
    assert any(
        Path(distribution.locate_file(file)).resolve() == module_file
        for file in distribution_files
        if str(file).endswith("dynamic_agent_runner/__init__.py")
    ), "DAR must be imported from the installed distribution, not a checkout"
