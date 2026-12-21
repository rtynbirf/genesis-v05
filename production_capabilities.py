"""Deprecated shim. storyboard/animatic now live only in previs_capability.py.

The former shots[]/animatic_timeline contract was removed: it reused the same artifact
kinds (storyboard_package) with an incompatible schema.
"""
from __future__ import annotations

from previs_capability import animatic, storyboard

__all__ = ["ProductionCapabilityError", "animatic", "storyboard"]


class ProductionCapabilityError(ValueError):
    """Kept for import compatibility."""
