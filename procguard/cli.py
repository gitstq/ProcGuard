#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ProcGuard CLI - Lightweight Process Guardian & Intelligent Monitor Engine
轻量级进程守护与智能监控引擎命令行接口
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Optional, List
import time

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from procguard import __version__, __description__
from procguard.core import ProcessManager, ProcessConfig, ProcessStatus
from procguard.tui import Dashboard, DashboardConfig
from procguard.utils import format_duration, format_uptime, colorize


def print_banner():
    """打印横幅"""
    banner = f"""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   ██████╗ ██████╗  ██████╗ ███████╗ ██████╗ ██████╗ ██╗   ██╗║
║  ██╔════╝██╔═══██╗██╔═══██╗██╔════╝██╔════╝██╔═══██╗╚██╗ ██╔╝║
║  ██║     ██║   ██║██║   ██║███████╗██║     ██║   ██║ ╚████╔╝ ║
║  ██║     ██║   ██║██║   ██║╚════██║██║     ██║   ██║  ╚██╔╝  ║
║  ╚██████╗╚██████╔╝╚██████╔╝███████║╚██████╗╚██████╔╝   ██║   ║
║   ╚═════╝ ╚═════╝  ╚═════╝ ╚══════╝ ╚═════╝ ╚═════╝    ╚═╝   ║
║                                                               ║
║  Lightweight Process Guardian & Intelligent Monitor Engine    ║
║  轻量级进程守护与智能监控引擎 v{__version__}                        ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def cmd_add(args):
    """添加进程"""
    manager = ProcessManager(args.log_dir)
    
    # 创建配置
    config = ProcessConfig(
        name=args.name,
        command=args.command,
        cwd=args.cwd or os.getcwd(),
        autostart=args.autostart,
    )
    
    # 添加环境变量
    if args.env:
        for env_str in args.env:
            if "=" in env_str:
                key, value = env_str.split("=", 1)
                config.env[key] = value
    
    # 添加参数
    if args.args:
        config.args = args.args
    
    try:
        process_id = manager.add_process(config)
        print(f"✓ Process '{args.name}' added with ID: {process_id}")
        
        if args.save:
            manager.save_state(args.save)
            print(f"✓ State saved to: {args.save}")
        
        if args.start:
            manager.start(process_id)
            print(f"✓ Process started")
            
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_start(args):
    """启动进程"""
    manager = ProcessManager(args.log_dir)
    
    if args.config:
        process_ids = manager.load_config(args.config)
        print(f"✓ Loaded {len(process_ids)} process(es) from {args.config}")
    
    if args.all:
        results = manager.start_all()
        success = sum(1 for v in results.values() if v)
        print(f"✓ Started {success}/{len(results)} process(es)")
    elif args.name:
        try:
            manager.start(args.name)
            print(f"✓ Process '{args.name}' started")
        except ValueError:
            # 尝试按名称查找
            for pid, info in manager.processes.items():
                if info.config.name == args.name:
                    manager.start(pid)
                    print(f"✓ Process '{args.name}' started")
                    return
            print(f"✗ Process '{args.name}' not found", file=sys.stderr)
            sys.exit(1)
    else:
        print("✗ Please specify --name or --all", file=sys.stderr)
        sys.exit(1)


def cmd_stop(args):
    """停止进程"""
    manager = ProcessManager(args.log_dir)
    
    if args.all:
        results = manager.stop_all()
        success = sum(1 for v in results.values() if v)
        print(f"✓ Stopped {success}/{len(results)} process(es)")
    elif args.name:
        try:
            manager.stop(args.name)
            print(f"✓ Process '{args.name}' stopped")
        except ValueError:
            # 尝试按名称查找
            for pid, info in manager.processes.items():
                if info.config.name == args.name:
                    manager.stop(pid)
                    print(f"✓ Process '{args.name}' stopped")
                    return
            print(f"✗ Process '{args.name}' not found", file=sys.stderr)
            sys.exit(1)
    else:
        print("✗ Please specify --name or --all", file=sys.stderr)
        sys.exit(1)


def cmd_restart(args):
    """重启进程"""
    manager = ProcessManager(args.log_dir)
    
    if args.name:
        try:
            manager.restart(args.name)
            print(f"✓ Process '{args.name}' restarted")
        except ValueError:
            # 尝试按名称查找
            for pid, info in manager.processes.items():
                if info.config.name == args.name:
                    manager.restart(pid)
                    print(f"✓ Process '{args.name}' restarted")
                    return
            print(f"✗ Process '{args.name}' not found", file=sys.stderr)
            sys.exit(1)
    else:
        print("✗ Please specify --name", file=sys.stderr)
        sys.exit(1)


def cmd_status(args):
    """查看状态"""
    manager = ProcessManager(args.log_dir)
    
    if args.config:
        manager.load_config(args.config)
    
    processes = manager.get_all_status()
    
    if not processes:
        print("No processes configured")
        return
    
    print("\n┌──────────────────────────────────────────────────────────────────────────────┐")
    print("│  NAME                 STATUS          PID      UPTIME        RESTARTS       │")
    print("├──────────────────────────────────────────────────────────────────────────────┤")
    
    for process_id, info in processes.items():
        name = info.config.name[:20].ljust(20)
        
        # 状态颜色
        status = info.status.value
        if info.status == ProcessStatus.RUNNING:
            status = f"\033[92m● {status}\033[0m"
        elif info.status == ProcessStatus.FAILED:
            status = f"\033[91m✗ {status}\033[0m"
        elif info.status == ProcessStatus.STOPPED:
            status = f"\033[90m○ {status}\033[0m"
        else:
            status = f"\033[93m◐ {status}\033[0m"
        
        pid = str(info.pid or "N/A").ljust(8)
        uptime = format_uptime(info.start_time).ljust(12)
        restarts = str(info.restart_count).ljust(8)
        
        print(f"│  {name}  {status:<20}  {pid}  {uptime}  {restarts}      │")
    
    print("└──────────────────────────────────────────────────────────────────────────────┘")
    
    # 统计
    running = sum(1 for i in processes.values() if i.status == ProcessStatus.RUNNING)
    stopped = sum(1 for i in processes.values() if i.status == ProcessStatus.STOPPED)
    failed = sum(1 for i in processes.values() if i.status == ProcessStatus.FAILED)
    
    print(f"\n  Total: {len(processes)} │ Running: {running} │ Stopped: {stopped} │ Failed: {failed}")


def cmd_list(args):
    """列出所有进程"""
    manager = ProcessManager(args.log_dir)
    
    if args.config:
        manager.load_config(args.config)
    
    processes = manager.get_all_status()
    
    if not processes:
        print("No processes configured")
        return
    
    print("\nConfigured Processes:")
    print("-" * 60)
    
    for process_id, info in processes.items():
        print(f"  • {info.config.name}")
        print(f"    ID: {process_id}")
        print(f"    Command: {info.config.command}")
        print(f"    Directory: {info.config.cwd}")
        print(f"    Autostart: {info.config.autostart}")
        print()


def cmd_monitor(args):
    """启动监控仪表盘"""
    manager = ProcessManager(args.log_dir)
    
    if args.config:
        manager.load_config(args.config)
    
    # 自动启动
    if args.autostart:
        for process_id, info in manager.processes.items():
            if info.config.autostart:
                manager.start(process_id)
    
    # 配置仪表盘
    config = DashboardConfig(
        refresh_interval=args.refresh,
        compact_mode=args.compact,
    )
    
    dashboard = Dashboard(manager, config)
    
    try:
        dashboard.start()
    except KeyboardInterrupt:
        print("\nExiting...")


def cmd_logs(args):
    """查看日志"""
    log_dir = Path(args.log_dir)
    
    if args.name:
        log_file = log_dir / args.name / f"{args.name}.log"
        if not log_file.exists():
            print(f"✗ No logs found for process '{args.name}'", file=sys.stderr)
            sys.exit(1)
        
        # 读取最后N行
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        if args.tail:
            lines = lines[-args.tail:]
        
        for line in lines:
            print(line.rstrip())
        
        # 实时跟踪
        if args.follow:
            import time
            with open(log_file, "r", encoding="utf-8") as f:
                f.seek(0, 2)  # 移动到文件末尾
                while True:
                    line = f.readline()
                    if line:
                        print(line.rstrip())
                    else:
                        time.sleep(0.1)
    else:
        # 列出所有日志
        print("Available logs:")
        for process_dir in log_dir.iterdir():
            if process_dir.is_dir():
                for log_file in process_dir.glob("*.log"):
                    size = log_file.stat().st_size
                    print(f"  • {process_dir.name}/{log_file.name} ({size} bytes)")


def cmd_init(args):
    """初始化配置文件"""
    config_path = Path(args.output)
    
    sample_config = {
        "processes": [
            {
                "name": "web-server",
                "command": "python -m http.server 8000",
                "cwd": "/var/www",
                "autostart": True,
                "restart": {
                    "policy": "on_failure",
                    "max_retries": 5,
                    "retry_delay": 1.0
                },
                "logging": {
                    "enabled": True,
                    "max_size_mb": 10,
                    "max_files": 5
                }
            },
            {
                "name": "worker",
                "command": "python worker.py",
                "cwd": "/app",
                "autostart": True,
                "env": {
                    "WORKER_ID": "1"
                }
            }
        ]
    }
    
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(sample_config, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Sample configuration created: {config_path}")


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        prog="procguard",
        description="Lightweight Process Guardian & Intelligent Monitor Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    
    parser.add_argument(
        "--log-dir",
        default="./logs",
        help="Log directory (default: ./logs)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # add 命令
    add_parser = subparsers.add_parser("add", help="Add a new process")
    add_parser.add_argument("name", help="Process name")
    add_parser.add_argument("command", help="Command to run")
    add_parser.add_argument("--cwd", help="Working directory")
    add_parser.add_argument("--env", action="append", help="Environment variable (KEY=VALUE)")
    add_parser.add_argument("--args", nargs="+", help="Command arguments")
    add_parser.add_argument("--autostart", action="store_true", help="Auto start on launch")
    add_parser.add_argument("--start", action="store_true", help="Start immediately after adding")
    add_parser.add_argument("--save", help="Save state to file")
    add_parser.set_defaults(func=cmd_add)
    
    # start 命令
    start_parser = subparsers.add_parser("start", help="Start process(es)")
    start_parser.add_argument("--name", help="Process name to start")
    start_parser.add_argument("--all", action="store_true", help="Start all processes")
    start_parser.add_argument("--config", help="Load processes from config file")
    start_parser.set_defaults(func=cmd_start)
    
    # stop 命令
    stop_parser = subparsers.add_parser("stop", help="Stop process(es)")
    stop_parser.add_argument("--name", help="Process name to stop")
    stop_parser.add_argument("--all", action="store_true", help="Stop all processes")
    stop_parser.set_defaults(func=cmd_stop)
    
    # restart 命令
    restart_parser = subparsers.add_parser("restart", help="Restart a process")
    restart_parser.add_argument("name", help="Process name to restart")
    restart_parser.set_defaults(func=cmd_restart)
    
    # status 命令
    status_parser = subparsers.add_parser("status", help="Show process status")
    status_parser.add_argument("--config", help="Load processes from config file")
    status_parser.set_defaults(func=cmd_status)
    
    # list 命令
    list_parser = subparsers.add_parser("list", help="List all processes")
    list_parser.add_argument("--config", help="Load processes from config file")
    list_parser.set_defaults(func=cmd_list)
    
    # monitor 命令
    monitor_parser = subparsers.add_parser("monitor", help="Start TUI dashboard")
    monitor_parser.add_argument("--config", help="Load processes from config file")
    monitor_parser.add_argument("--autostart", action="store_true", help="Auto start processes")
    monitor_parser.add_argument("--refresh", type=float, default=1.0, help="Refresh interval")
    monitor_parser.add_argument("--compact", action="store_true", help="Compact mode")
    monitor_parser.set_defaults(func=cmd_monitor)
    
    # logs 命令
    logs_parser = subparsers.add_parser("logs", help="View process logs")
    logs_parser.add_argument("name", nargs="?", help="Process name")
    logs_parser.add_argument("--tail", type=int, default=20, help="Number of lines to show")
    logs_parser.add_argument("--follow", "-f", action="store_true", help="Follow log output")
    logs_parser.set_defaults(func=cmd_logs)
    
    # init 命令
    init_parser = subparsers.add_parser("init", help="Create sample configuration")
    init_parser.add_argument("--output", "-o", default="procguard.json", help="Output file")
    init_parser.set_defaults(func=cmd_init)
    
    args = parser.parse_args()
    
    if args.command is None:
        print_banner()
        parser.print_help()
        return
    
    args.func(args)


if __name__ == "__main__":
    main()
