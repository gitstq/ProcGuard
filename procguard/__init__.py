#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ProcGuard - Lightweight Process Guardian & Intelligent Monitor Engine
轻量级进程守护与智能监控引擎

Author: ProcGuard Team
License: MIT
"""

__version__ = "1.0.0"
__author__ = "ProcGuard Team"
__description__ = "Lightweight Process Guardian & Intelligent Monitor Engine"

from procguard.core.process_manager import ProcessManager
from procguard.core.process_config import ProcessConfig
from procguard.core.restart_policy import RestartPolicy
from procguard.tui.dashboard import Dashboard

__all__ = [
    "ProcessManager",
    "ProcessConfig", 
    "RestartPolicy",
    "Dashboard",
    "__version__",
    "__author__",
    "__description__",
]
