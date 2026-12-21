#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.6 — runtime workers, artifact provenance, retries and recovery.

Workers are registered by capability. A task is accepted only when its worker
returns every declared output; outputs become immutable content-addressed
artifacts. Task fingerprints provide in-process idempotent reuse. The registry and event journal can be persisted across process restarts; worker
callables remain explicitly registered and outputs must be JSON-serializable.
stdlib only.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import asdict
import json
import os
from pathlib import Path
from threading import Lock
from time import time
from uuid import uuid4
from typing import Callable

from engine_v0_2 import canonical, digest
from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec

# NOTE: Full file restored in next commit if truncated — see local patch
raise SystemExit('incomplete push — do not use')
