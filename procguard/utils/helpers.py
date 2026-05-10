#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Utility Functions
工具函数
"""

import os
import sys
import shutil
import time
from datetime import datetime, timedelta
from typing import Optional, Tuple, List, Dict, Any
import json


def format_duration(seconds: float) -> str:
    """格式化持续时间"""
    if seconds < 0:
        return "N/A"
    
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"
    else:
        days = int(seconds // 86400)
        hours = int((seconds % 86400) // 3600)
        return f"{days}d {hours}h"


def format_bytes(size: float) -> str:
    """格式化字节数"""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}PB"


def format_timestamp(dt: Optional[datetime]) -> str:
    """格式化时间戳"""
    if dt is None:
        return "N/A"
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def format_uptime(start_time: Optional[datetime]) -> str:
    """格式化运行时间"""
    if start_time is None:
        return "N/A"
    
    elapsed = (datetime.now() - start_time).total_seconds()
    return format_duration(elapsed)


def get_terminal_size() -> Tuple[int, int]:
    """获取终端大小"""
    try:
        size = shutil.get_terminal_size()
        return size.columns, size.lines
    except Exception:
        return 80, 24


def clear_screen():
    """清屏"""
    os.system("cls" if os.name == "nt" else "clear")


def is_root() -> bool:
    """检查是否以root权限运行"""
    return os.geteuid() == 0 if hasattr(os, "geteuid") else False


def get_process_info_by_pid(pid: int) -> Optional[Dict[str, Any]]:
    """通过PID获取进程信息"""
    if sys.platform == "win32":
        return _get_process_info_windows(pid)
    else:
        return _get_process_info_linux(pid)


def _get_process_info_linux(pid: int) -> Optional[Dict[str, Any]]:
    """Linux下获取进程信息"""
    try:
        info = {"pid": pid}
        
        # 读取 /proc/[pid]/stat
        stat_path = f"/proc/{pid}/stat"
        if os.path.exists(stat_path):
            with open(stat_path, "r") as f:
                stat = f.read().split()
                info["state"] = stat[2]
                info["ppid"] = int(stat[3])
                info["utime"] = int(stat[13])
                info["stime"] = int(stat[14])
        
        # 读取 /proc/[pid]/cmdline
        cmdline_path = f"/proc/{pid}/cmdline"
        if os.path.exists(cmdline_path):
            with open(cmdline_path, "r") as f:
                cmdline = f.read().replace("\x00", " ").strip()
                info["cmdline"] = cmdline
        
        # 读取 /proc/[pid]/status
        status_path = f"/proc/{pid}/status"
        if os.path.exists(status_path):
            with open(status_path, "r") as f:
                for line in f:
                    if line.startswith("Name:"):
                        info["name"] = line.split(":")[1].strip()
                    elif line.startswith("VmRSS:"):
                        info["memory_kb"] = int(line.split()[1])
                    elif line.startswith("Threads:"):
                        info["threads"] = int(line.split()[1])
        
        return info
        
    except (FileNotFoundError, PermissionError, ProcessLookupError):
        return None


def _get_process_info_windows(pid: int) -> Optional[Dict[str, Any]]:
    """Windows下获取进程信息"""
    try:
        import psutil
        p = psutil.Process(pid)
        return {
            "pid": pid,
            "name": p.name(),
            "cmdline": " ".join(p.cmdline()) if p.cmdline() else "",
            "memory_mb": p.memory_info().rss / (1024 * 1024),
            "cpu_percent": p.cpu_percent(),
        }
    except Exception:
        return None


def check_port_available(port: int, host: str = "localhost") -> bool:
    """检查端口是否可用"""
    import socket
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex((host, port))
            return result != 0
    except Exception:
        return True


def find_available_port(start_port: int = 8000, max_attempts: int = 100) -> int:
    """查找可用端口"""
    for port in range(start_port, start_port + max_attempts):
        if check_port_available(port):
            return port
    raise RuntimeError(f"No available port found in range {start_port}-{start_port + max_attempts}")


def ensure_directory(path: str) -> str:
    """确保目录存在"""
    os.makedirs(path, exist_ok=True)
    return path


def read_json_file(filepath: str) -> Any:
    """读取JSON文件"""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json_file(filepath: str, data: Any, indent: int = 2):
    """写入JSON文件"""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)


def truncate_string(s: str, max_length: int, suffix: str = "...") -> str:
    """截断字符串"""
    if len(s) <= max_length:
        return s
    return s[:max_length - len(suffix)] + suffix


def colorize(text: str, color: str) -> str:
    """给文本添加颜色"""
    colors = {
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
    }
    
    if color not in colors:
        return text
    
    return f"{colors[color]}{text}{colors['reset']}"


def strip_ansi(text: str) -> str:
    """移除ANSI转义序列"""
    import re
    ansi_escape = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
    return ansi_escape.sub("", text)


class Spinner:
    """简单的加载动画"""
    
    CHARS = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    
    def __init__(self, message: str = "Loading"):
        self.message = message
        self._index = 0
    
    def __iter__(self):
        return self
    
    def __next__(self) -> str:
        char = self.CHARS[self._index]
        self._index = (self._index + 1) % len(self.CHARS)
        return f"{char} {self.message}"


class Timer:
    """简单计时器"""
    
    def __init__(self):
        self._start_time = None
        self._elapsed = 0.0
    
    def start(self):
        self._start_time = time.time()
    
    def stop(self) -> float:
        if self._start_time:
            self._elapsed = time.time() - self._start_time
            self._start_time = None
        return self._elapsed
    
    @property
    def elapsed(self) -> float:
        if self._start_time:
            return time.time() - self._start_time
        return self._elapsed
    
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, *args):
        self.stop()
