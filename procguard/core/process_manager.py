#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Process Manager Module
进程管理器模块
"""

import os
import sys
import signal
import subprocess
import threading
import time
import logging
import shutil
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import json

from procguard.core.process_config import (
    ProcessConfig, RestartPolicyType, LogRotationPolicy
)


class ProcessStatus(Enum):
    """进程状态"""
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    RESTARTING = "restarting"
    FAILED = "failed"
    UNKNOWN = "unknown"


@dataclass
class ProcessInfo:
    """进程运行信息"""
    config: ProcessConfig
    pid: Optional[int] = None
    status: ProcessStatus = ProcessStatus.STOPPED
    start_time: Optional[datetime] = None
    stop_time: Optional[datetime] = None
    restart_count: int = 0
    last_restart_time: Optional[datetime] = None
    exit_code: Optional[int] = None
    stdout_line_count: int = 0
    stderr_line_count: int = 0
    cpu_percent: float = 0.0
    memory_mb: float = 0.0
    
    # 内部状态
    process: Optional[subprocess.Popen] = None
    monitor_thread: Optional[threading.Thread] = None
    log_file: Optional[logging.Logger] = None
    _stop_monitor: bool = False
    _success_timer: float = 0.0


class ProcessManager:
    """进程管理器"""
    
    def __init__(self, log_dir: str = "./logs"):
        self.processes: Dict[str, ProcessInfo] = {}
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._shutdown = False
        self._event_callbacks: Dict[str, List[Callable]] = {
            "process_started": [],
            "process_stopped": [],
            "process_failed": [],
            "process_restarted": [],
            "process_status_changed": [],
        }
        
        # 设置信号处理
        self._setup_signal_handlers()
    
    def _setup_signal_handlers(self):
        """设置信号处理器"""
        def signal_handler(signum, frame):
            self._shutdown = True
            self.stop_all()
            sys.exit(0)
        
        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)
    
    def on(self, event: str, callback: Callable):
        """注册事件回调"""
        if event in self._event_callbacks:
            self._event_callbacks[event].append(callback)
    
    def _emit(self, event: str, *args, **kwargs):
        """触发事件"""
        for callback in self._event_callbacks.get(event, []):
            try:
                callback(*args, **kwargs)
            except Exception as e:
                logging.error(f"Event callback error: {e}")
    
    def add_process(self, config: ProcessConfig) -> str:
        """添加进程配置"""
        with self._lock:
            process_id = config.id
            
            if process_id in self.processes:
                raise ValueError(f"Process '{config.name}' already exists")
            
            # 验证配置
            errors = config.validate()
            if errors:
                raise ValueError(f"Invalid config: {', '.join(errors)}")
            
            # 创建进程信息
            info = ProcessInfo(config=config)
            
            # 设置日志
            self._setup_process_logger(info)
            
            self.processes[process_id] = info
            return process_id
    
    def _setup_process_logger(self, info: ProcessInfo):
        """设置进程日志记录器"""
        if not info.config.logging.enabled:
            return
        
        log_config = info.config.logging
        log_path = self.log_dir / info.config.name
        log_path.mkdir(parents=True, exist_ok=True)
        
        # 创建日志记录器
        logger = logging.getLogger(f"procguard.{info.config.name}")
        logger.setLevel(logging.DEBUG)
        
        # 文件处理器
        log_file = log_path / f"{info.config.name}.log"
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            log_config.format,
            datefmt=log_config.date_format
        ))
        logger.addHandler(handler)
        
        info.log_file = logger
    
    def start(self, process_id: str) -> bool:
        """启动指定进程"""
        with self._lock:
            if process_id not in self.processes:
                raise ValueError(f"Process '{process_id}' not found")
            
            info = self.processes[process_id]
            
            if info.status in [ProcessStatus.RUNNING, ProcessStatus.STARTING]:
                return True
            
            return self._start_process(info)
    
    def _start_process(self, info: ProcessInfo) -> bool:
        """内部启动进程"""
        config = info.config
        
        try:
            info.status = ProcessStatus.STARTING
            self._emit("process_status_changed", info)
            
            # 准备环境变量
            env = os.environ.copy()
            env.update(config.env)
            
            # 准备命令
            cmd = [config.command] + config.args
            
            # 如果命令是shell命令，使用shell执行
            if " " in config.command or not shutil.which(config.command):
                cmd = config.command
                if config.args:
                    cmd = f"{config.command} {' '.join(config.args)}"
                shell = True
            else:
                shell = False
            
            # 创建进程
            process = subprocess.Popen(
                cmd,
                cwd=config.cwd,
                env=env,
                shell=shell,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,  # 行缓冲
            )
            
            info.process = process
            info.pid = process.pid
            info.start_time = datetime.now()
            info.exit_code = None
            info._success_timer = time.time()
            
            # 启动监控线程
            info._stop_monitor = False
            info.monitor_thread = threading.Thread(
                target=self._monitor_process,
                args=(info,),
                daemon=True
            )
            info.monitor_thread.start()
            
            info.status = ProcessStatus.RUNNING
            self._emit("process_started", info)
            self._emit("process_status_changed", info)
            
            if info.log_file:
                info.log_file.info(f"Process started with PID {info.pid}")
            
            return True
            
        except Exception as e:
            info.status = ProcessStatus.FAILED
            info.exit_code = -1
            self._emit("process_failed", info, str(e))
            self._emit("process_status_changed", info)
            
            if info.log_file:
                info.log_file.error(f"Failed to start process: {e}")
            
            return False
    
    def _monitor_process(self, info: ProcessInfo):
        """监控进程"""
        if not info.process:
            return
        
        process = info.process
        config = info.config
        
        def read_stream(stream, is_stderr=False):
            """读取输出流"""
            try:
                for line in iter(stream.readline, ""):
                    if info._stop_monitor:
                        break
                    
                    line = line.rstrip("\n\r")
                    
                    if is_stderr:
                        info.stderr_line_count += 1
                        if info.log_file:
                            info.log_file.error(line)
                    else:
                        info.stdout_line_count += 1
                        if info.log_file:
                            info.log_file.info(line)
                    
            except Exception:
                pass
        
        # 启动输出读取线程
        stdout_thread = threading.Thread(
            target=read_stream,
            args=(process.stdout, False),
            daemon=True
        )
        stderr_thread = threading.Thread(
            target=read_stream,
            args=(process.stderr, True),
            daemon=True
        )
        stdout_thread.start()
        stderr_thread.start()
        
        # 等待进程结束
        while not info._stop_monitor:
            exit_code = process.poll()
            
            if exit_code is not None:
                info.exit_code = exit_code
                break
            
            # 更新资源使用
            self._update_resource_usage(info)
            
            time.sleep(1)
        
        # 进程结束处理
        if not info._stop_monitor:
            self._handle_process_exit(info)
    
    def _update_resource_usage(self, info: ProcessInfo):
        """更新资源使用情况"""
        try:
            import resource
            
            if info.pid:
                # 获取内存使用
                try:
                    with open(f"/proc/{info.pid}/status", "r") as f:
                        for line in f:
                            if line.startswith("VmRSS:"):
                                info.memory_mb = float(line.split()[1]) / 1024
                                break
                except (FileNotFoundError, PermissionError):
                    pass
                
                # 获取CPU使用 (简化版本)
                try:
                    with open(f"/proc/{info.pid}/stat", "r") as f:
                        stat = f.read().split()
                        # 简化的CPU计算
                        utime = int(stat[13])
                        stime = int(stat[14])
                        total_time = utime + stime
                        # 这里只是一个近似值
                        info.cpu_percent = min(100.0, total_time / 100.0)
                except (FileNotFoundError, PermissionError, IndexError):
                    pass
                    
        except Exception:
            pass
    
    def _handle_process_exit(self, info: ProcessInfo):
        """处理进程退出"""
        config = info.config
        
        if info.log_file:
            info.log_file.info(
                f"Process exited with code {info.exit_code}"
            )
        
        # 检查是否需要重启
        should_restart = False
        
        if config.restart.policy == RestartPolicyType.ALWAYS:
            should_restart = True
        elif config.restart.policy == RestartPolicyType.ON_FAILURE:
            should_restart = info.exit_code != 0
        elif config.restart.policy == RestartPolicyType.UNLESS_STOPPED:
            if not info._stop_monitor:
                should_restart = True
        
        if should_restart and info.restart_count < config.restart.max_retries:
            # 检查成功运行时间
            success_time = time.time() - info._success_timer
            if success_time >= config.restart.success_threshold:
                info.restart_count = 0
            else:
                info.restart_count += 1
            
            if info.restart_count < config.restart.max_retries:
                # 计算延迟
                if config.restart.exponential_backoff:
                    delay = min(
                        config.restart.retry_delay * (2 ** (info.restart_count - 1)),
                        config.restart.max_delay
                    )
                else:
                    delay = config.restart.retry_delay
                
                if info.log_file:
                    info.log_file.info(
                        f"Restarting in {delay:.1f}s (attempt {info.restart_count + 1}/{config.restart.max_retries})"
                    )
                
                time.sleep(delay)
                
                info.status = ProcessStatus.RESTARTING
                self._emit("process_restarted", info)
                self._emit("process_status_changed", info)
                
                self._start_process(info)
            else:
                info.status = ProcessStatus.FAILED
                self._emit("process_failed", info, "Max retries exceeded")
                self._emit("process_status_changed", info)
        else:
            if info.exit_code == 0:
                info.status = ProcessStatus.STOPPED
            else:
                info.status = ProcessStatus.FAILED
            
            self._emit("process_stopped", info)
            self._emit("process_status_changed", info)
    
    def stop(self, process_id: str, timeout: Optional[int] = None) -> bool:
        """停止指定进程"""
        with self._lock:
            if process_id not in self.processes:
                raise ValueError(f"Process '{process_id}' not found")
            
            info = self.processes[process_id]
            return self._stop_process(info, timeout)
    
    def _stop_process(self, info: ProcessInfo, timeout: Optional[int] = None) -> bool:
        """内部停止进程"""
        if info.status not in [ProcessStatus.RUNNING, ProcessStatus.STARTING]:
            return True
        
        if not info.process:
            return True
        
        config = info.config
        timeout = timeout or config.stop_timeout
        
        try:
            info.status = ProcessStatus.STOPPING
            self._emit("process_status_changed", info)
            
            # 停止监控
            info._stop_monitor = True
            
            # 发送停止信号
            sig = getattr(signal, config.stop_signal, signal.SIGTERM)
            info.process.send_signal(sig)
            
            # 等待进程结束
            try:
                info.process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                # 强制终止
                info.process.kill()
                info.process.wait(timeout=5)
            
            info.stop_time = datetime.now()
            info.status = ProcessStatus.STOPPED
            info.pid = None
            
            self._emit("process_stopped", info)
            self._emit("process_status_changed", info)
            
            if info.log_file:
                info.log_file.info("Process stopped")
            
            return True
            
        except Exception as e:
            if info.log_file:
                info.log_file.error(f"Failed to stop process: {e}")
            return False
    
    def restart(self, process_id: str) -> bool:
        """重启指定进程"""
        with self._lock:
            if process_id not in self.processes:
                raise ValueError(f"Process '{process_id}' not found")
            
            info = self.processes[process_id]
            
            if self._stop_process(info):
                info.restart_count = 0  # 手动重启重置计数
                return self._start_process(info)
            
            return False
    
    def start_all(self) -> Dict[str, bool]:
        """启动所有进程"""
        results = {}
        
        # 按优先级排序
        sorted_processes = sorted(
            self.processes.items(),
            key=lambda x: x[1].config.priority
        )
        
        for process_id, info in sorted_processes:
            if info.config.autostart:
                results[process_id] = self.start(process_id)
        
        return results
    
    def stop_all(self) -> Dict[str, bool]:
        """停止所有进程"""
        results = {}
        
        for process_id in list(self.processes.keys()):
            results[process_id] = self.stop(process_id)
        
        return results
    
    def get_status(self, process_id: str) -> Optional[ProcessInfo]:
        """获取进程状态"""
        return self.processes.get(process_id)
    
    def get_all_status(self) -> Dict[str, ProcessInfo]:
        """获取所有进程状态"""
        return dict(self.processes)
    
    def remove_process(self, process_id: str) -> bool:
        """移除进程"""
        with self._lock:
            if process_id not in self.processes:
                return False
            
            info = self.processes[process_id]
            
            # 先停止进程
            if info.status in [ProcessStatus.RUNNING, ProcessStatus.STARTING]:
                self._stop_process(info)
            
            del self.processes[process_id]
            return True
    
    def load_config(self, filepath: str) -> List[str]:
        """从配置文件加载进程"""
        from procguard.core.process_config import load_config_file
        
        configs = load_config_file(filepath)
        process_ids = []
        
        for config in configs:
            process_id = self.add_process(config)
            process_ids.append(process_id)
        
        return process_ids
    
    def save_state(self, filepath: str):
        """保存当前状态"""
        state = {
            "processes": [],
            "saved_at": datetime.now().isoformat()
        }
        
        for info in self.processes.values():
            process_state = {
                "config": info.config.to_dict(),
                "status": info.status.value,
                "restart_count": info.restart_count,
            }
            state["processes"].append(process_state)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    
    def load_state(self, filepath: str):
        """加载保存的状态"""
        with open(filepath, "r", encoding="utf-8") as f:
            state = json.load(f)
        
        for process_state in state.get("processes", []):
            config = ProcessConfig.from_dict(process_state["config"])
            process_id = self.add_process(config)
            
            # 恢复重启计数
            if process_id in self.processes:
                self.processes[process_id].restart_count = process_state.get("restart_count", 0)
