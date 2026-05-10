#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TUI Dashboard Module
终端用户界面仪表盘模块
"""

import os
import sys
import time
import threading
from datetime import datetime
from typing import Optional, Dict, List, Callable, Any
from dataclasses import dataclass
import shutil

from procguard.core.process_manager import ProcessManager, ProcessInfo, ProcessStatus
from procguard.utils.helpers import (
    format_duration,
    format_bytes,
    format_uptime,
    get_terminal_size,
    clear_screen,
    colorize,
    truncate_string,
)


# ANSI颜色代码
class Colors:
    """ANSI颜色常量"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # 前景色
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    
    # 背景色
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"


def get_status_color(status: ProcessStatus) -> str:
    """获取状态对应的颜色"""
    colors = {
        ProcessStatus.RUNNING: Colors.GREEN,
        ProcessStatus.STOPPED: Colors.DIM,
        ProcessStatus.STARTING: Colors.YELLOW,
        ProcessStatus.STOPPING: Colors.YELLOW,
        ProcessStatus.RESTARTING: Colors.CYAN,
        ProcessStatus.FAILED: Colors.RED,
        ProcessStatus.UNKNOWN: Colors.DIM,
    }
    return colors.get(status, Colors.WHITE)


def get_status_icon(status: ProcessStatus) -> str:
    """获取状态对应的图标"""
    icons = {
        ProcessStatus.RUNNING: "●",
        ProcessStatus.STOPPED: "○",
        ProcessStatus.STARTING: "◐",
        ProcessStatus.STOPPING: "◑",
        ProcessStatus.RESTARTING: "↻",
        ProcessStatus.FAILED: "✗",
        ProcessStatus.UNKNOWN: "?",
    }
    return icons.get(status, "?")


@dataclass
class DashboardConfig:
    """仪表盘配置"""
    refresh_interval: float = 1.0  # 刷新间隔(秒)
    show_header: bool = True
    show_footer: bool = True
    show_resource_usage: bool = True
    color_enabled: bool = True
    compact_mode: bool = False


class Dashboard:
    """TUI仪表盘"""
    
    def __init__(
        self,
        process_manager: ProcessManager,
        config: Optional[DashboardConfig] = None
    ):
        self.manager = process_manager
        self.config = config or DashboardConfig()
        self._running = False
        self._refresh_thread: Optional[threading.Thread] = None
        self._input_thread: Optional[threading.Thread] = None
        self._selected_index = 0
        self._message: Optional[str] = None
        self._message_time: float = 0
        self._start_time = time.time()
        
        # 注册事件回调
        self.manager.on("process_status_changed", self._on_status_changed)
    
    def _on_status_changed(self, info: ProcessInfo):
        """进程状态变化回调"""
        self._show_message(f"Process '{info.config.name}' status: {info.status.value}")
    
    def _show_message(self, message: str, duration: float = 3.0):
        """显示临时消息"""
        self._message = message
        self._message_time = time.time() + duration
    
    def start(self):
        """启动仪表盘"""
        self._running = True
        
        # 隐藏光标
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()
        
        # 启动刷新线程
        self._refresh_thread = threading.Thread(target=self._refresh_loop, daemon=True)
        self._refresh_thread.start()
        
        # 启动输入线程
        self._input_thread = threading.Thread(target=self._input_loop, daemon=True)
        self._input_thread.start()
        
        # 主循环
        try:
            while self._running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()
    
    def stop(self):
        """停止仪表盘"""
        self._running = False
        
        # 显示光标
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()
        
        # 清屏
        clear_screen()
    
    def _refresh_loop(self):
        """刷新循环"""
        while self._running:
            self._render()
            time.sleep(self.config.refresh_interval)
    
    def _input_loop(self):
        """输入循环"""
        try:
            import termios
            import tty
            
            old_settings = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())
            
            try:
                while self._running:
                    ch = sys.stdin.read(1)
                    self._handle_input(ch)
            finally:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                
        except ImportError:
            # Windows或其他平台
            pass
    
    def _handle_input(self, ch: str):
        """处理输入"""
        if ch == "q" or ch == "\x03":  # q or Ctrl+C
            self._running = False
        elif ch == "j" or ch == "\x1b[B":  # 下
            self._move_selection(1)
        elif ch == "k" or ch == "\x1b[A":  # 上
            self._move_selection(-1)
        elif ch == "s":  # 启动
            self._start_selected()
        elif ch == "x":  # 停止
            self._stop_selected()
        elif ch == "r":  # 重启
            self._restart_selected()
        elif ch == "a":  # 启动所有
            self.manager.start_all()
            self._show_message("Started all processes")
        elif ch == "z":  # 停止所有
            self.manager.stop_all()
            self._show_message("Stopped all processes")
        elif ch == "?":  # 帮助
            self._show_message("j/k: Navigate | s: Start | x: Stop | r: Restart | a: Start All | z: Stop All | q: Quit")
    
    def _move_selection(self, delta: int):
        """移动选择"""
        processes = list(self.manager.processes.keys())
        if not processes:
            return
        
        self._selected_index = max(0, min(len(processes) - 1, self._selected_index + delta))
    
    def _get_selected_id(self) -> Optional[str]:
        """获取当前选中的进程ID"""
        processes = list(self.manager.processes.keys())
        if not processes or self._selected_index >= len(processes):
            return None
        return processes[self._selected_index]
    
    def _start_selected(self):
        """启动选中的进程"""
        process_id = self._get_selected_id()
        if process_id:
            try:
                self.manager.start(process_id)
                self._show_message(f"Started process")
            except Exception as e:
                self._show_message(f"Error: {e}")
    
    def _stop_selected(self):
        """停止选中的进程"""
        process_id = self._get_selected_id()
        if process_id:
            try:
                self.manager.stop(process_id)
                self._show_message(f"Stopped process")
            except Exception as e:
                self._show_message(f"Error: {e}")
    
    def _restart_selected(self):
        """重启选中的进程"""
        process_id = self._get_selected_id()
        if process_id:
            try:
                self.manager.restart(process_id)
                self._show_message(f"Restarted process")
            except Exception as e:
                self._show_message(f"Error: {e}")
    
    def _render(self):
        """渲染界面"""
        width, height = get_terminal_size()
        
        # 构建输出
        lines = []
        
        # 标题栏
        if self.config.show_header:
            lines.append(self._render_header(width))
        
        # 进程列表
        lines.extend(self._render_process_list(width))
        
        # 资源使用
        if self.config.show_resource_usage:
            lines.append(self._render_resources(width))
        
        # 消息栏
        if self._message and time.time() < self._message_time:
            lines.append("")
            lines.append(self._render_message(width))
        
        # 底部栏
        if self.config.show_footer:
            lines.append(self._render_footer(width))
        
        # 清屏并输出
        output = "\n".join(lines)
        
        # 移动光标到左上角
        sys.stdout.write("\033[H")
        sys.stdout.write(output)
        
        # 清除剩余内容
        remaining = height - len(lines)
        if remaining > 0:
            sys.stdout.write("\033[J")
        
        sys.stdout.flush()
    
    def _render_header(self, width: int) -> str:
        """渲染标题栏"""
        uptime = format_duration(time.time() - self._start_time)
        title = f"  ProcGuard Dashboard  │  Uptime: {uptime}  │  Processes: {len(self.manager.processes)}  "
        
        if self.config.color_enabled:
            title = f"{Colors.BOLD}{Colors.CYAN}{title}{Colors.RESET}"
        
        # 居中
        padding = max(0, (width - len(title)) // 2)
        return " " * padding + title
    
    def _render_process_list(self, width: int) -> List[str]:
        """渲染进程列表"""
        lines = []
        
        # 表头
        if self.config.compact_mode:
            header = f"  {'NAME':<20} {'STATUS':<10} {'UPTIME':<12} {'RESTARTS':<8}"
        else:
            header = f"  {'NAME':<20} {'STATUS':<10} {'PID':<8} {'UPTIME':<12} {'CPU':<8} {'MEM':<10} {'RESTARTS':<8}"
        
        if self.config.color_enabled:
            header = f"{Colors.DIM}{header}{Colors.RESET}"
        
        lines.append("")
        lines.append(header)
        lines.append("  " + "─" * (width - 4))
        
        # 进程行
        process_items = list(self.manager.processes.items())
        
        for i, (process_id, info) in enumerate(process_items):
            is_selected = i == self._selected_index
            
            # 状态
            status_color = get_status_color(info.status) if self.config.color_enabled else ""
            status_icon = get_status_icon(info.status)
            status_text = f"{status_icon} {info.status.value}"
            
            if self.config.color_enabled:
                status_text = f"{status_color}{status_text}{Colors.RESET}"
            
            # 运行时间
            uptime = format_uptime(info.start_time)
            
            if self.config.compact_mode:
                row = f"  {truncate_string(info.config.name, 20):<20} {status_text:<20} {uptime:<12} {info.restart_count:<8}"
            else:
                pid = str(info.pid) if info.pid else "N/A"
                cpu = f"{info.cpu_percent:.1f}%"
                mem = f"{info.memory_mb:.1f}MB"
                
                row = f"  {truncate_string(info.config.name, 20):<20} {status_text:<20} {pid:<8} {uptime:<12} {cpu:<8} {mem:<10} {info.restart_count:<8}"
            
            # 高亮选中行
            if is_selected and self.config.color_enabled:
                row = f"{Colors.BOLD}> {row[2:]}{Colors.RESET}"
            
            lines.append(row)
        
        if not process_items:
            lines.append("  No processes configured")
        
        return lines
    
    def _render_resources(self, width: int) -> List[str]:
        """渲染资源使用"""
        lines = []
        lines.append("")
        lines.append("  " + "─" * (width - 4))
        
        # 计算总资源
        total_cpu = sum(info.cpu_percent for info in self.manager.processes.values())
        total_mem = sum(info.memory_mb for info in self.manager.processes.values())
        running_count = sum(1 for info in self.manager.processes.values() if info.status == ProcessStatus.RUNNING)
        
        resource_line = f"  Total: {running_count} running │ CPU: {total_cpu:.1f}% │ Memory: {total_mem:.1f}MB"
        
        if self.config.color_enabled:
            resource_line = f"{Colors.DIM}{resource_line}{Colors.RESET}"
        
        lines.append(resource_line)
        
        return lines
    
    def _render_message(self, width: int) -> str:
        """渲染消息"""
        if self.config.color_enabled:
            return f"  {Colors.YELLOW}ℹ {self._message}{Colors.RESET}"
        return f"  ℹ {self._message}"
    
    def _render_footer(self, width: int) -> str:
        """渲染底部栏"""
        footer = "  [j/k] Navigate  [s] Start  [x] Stop  [r] Restart  [a] Start All  [z] Stop All  [q] Quit  "
        
        if self.config.color_enabled:
            footer = f"{Colors.DIM}{footer}{Colors.RESET}"
        
        return footer


def run_dashboard(manager: ProcessManager, config: Optional[DashboardConfig] = None):
    """运行仪表盘"""
    dashboard = Dashboard(manager, config)
    dashboard.start()
