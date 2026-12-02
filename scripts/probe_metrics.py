"""Host resource snapshots used by opt-in model qualification probes."""

from __future__ import annotations

import resource
import sys


def mps_memory_snapshot(torch_module) -> dict[str, int]:
    """Return process peak RSS and synchronized post-inference MPS readings."""
    torch_module.mps.synchronize()
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":
        peak_rss *= 1024
    return {
        "peak_process_rss_bytes": int(peak_rss),
        "mps_current_allocated_bytes": int(
            torch_module.mps.current_allocated_memory()
        ),
        "mps_driver_allocated_bytes": int(
            torch_module.mps.driver_allocated_memory()
        ),
        "mps_recommended_max_bytes": int(
            torch_module.mps.recommended_max_memory()
        ),
    }
