#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ProcGuard TUI Module
"""

from procguard.tui.dashboard import (
    Dashboard,
    DashboardConfig,
    Colors,
    get_status_color,
    get_status_icon,
    run_dashboard,
)

__all__ = [
    "Dashboard",
    "DashboardConfig",
    "Colors",
    "get_status_color",
    "get_status_icon",
    "run_dashboard",
]
