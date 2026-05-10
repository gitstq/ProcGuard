#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Log Manager Module
日志管理模块
"""

import os
import sys
import logging
import gzip
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Callable
import threading
import re


class RotatingFileHandler(logging.Handler):
    """自定义轮转文件处理器"""
    
    def __init__(
        self,
        filepath: str,
        max_size_mb: int = 10,
        max_files: int = 5,
        encoding: str = "utf-8"
    ):
        super().__init__()
        self.filepath = Path(filepath)
        self.max_size = max_size_mb * 1024 * 1024
        self.max_files = max_files
        self.encoding = encoding
        
        # 确保目录存在
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        
        # 当前文件
        self._current_file: Optional[object] = None
        self._current_size = 0
        self._lock = threading.Lock()
        
        # 打开当前文件
        self._open_file()
    
    def _open_file(self):
        """打开日志文件"""
        if self._current_file:
            self._current_file.close()
        
        self._current_file = open(self.filepath, "a", encoding=self.encoding)
        self._current_size = self.filepath.stat().st_size if self.filepath.exists() else 0
    
    def _rotate(self):
        """轮转日志文件"""
        if self._current_file:
            self._current_file.close()
        
        # 删除最旧的文件
        oldest = self._get_oldest_backup()
        if oldest and oldest.exists():
            oldest.unlink()
        
        # 重命名现有备份
        for i in range(self.max_files - 2, -1, -1):
            old_path = self._get_backup_path(i)
            new_path = self._get_backup_path(i + 1)
            if old_path.exists():
                shutil.move(str(old_path), str(new_path))
        
        # 重命名当前文件
        if self.filepath.exists():
            backup_path = self._get_backup_path(0)
            shutil.move(str(self.filepath), str(backup_path))
        
        # 打开新文件
        self._open_file()
    
    def _get_backup_path(self, index: int) -> Path:
        """获取备份文件路径"""
        return self.filepath.with_suffix(f".{index}.log")
    
    def _get_oldest_backup(self) -> Path:
        """获取最旧的备份文件"""
        return self._get_backup_path(self.max_files - 1)
    
    def emit(self, record):
        """写入日志记录"""
        try:
            msg = self.format(record)
            
            with self._lock:
                # 检查是否需要轮转
                if self._current_size + len(msg.encode(self.encoding)) > self.max_size:
                    self._rotate()
                
                # 写入
                self._current_file.write(msg + "\n")
                self._current_file.flush()
                self._current_size += len(msg.encode(self.encoding)) + 1
                
        except Exception:
            self.handleError(record)
    
    def close(self):
        """关闭处理器"""
        if self._current_file:
            self._current_file.close()
        super().close()


class TimeRotatingFileHandler(logging.Handler):
    """按时间轮转的文件处理器"""
    
    def __init__(
        self,
        filepath: str,
        when: str = "midnight",
        interval: int = 1,
        max_files: int = 7,
        encoding: str = "utf-8"
    ):
        super().__init__()
        self.filepath = Path(filepath)
        self.when = when
        self.interval = interval
        self.max_files = max_files
        self.encoding = encoding
        
        # 确保目录存在
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        
        self._current_file: Optional[object] = None
        self._current_date: Optional[str] = None
        self._lock = threading.Lock()
        
        self._open_file()
    
    def _get_date_str(self) -> str:
        """获取当前日期字符串"""
        now = datetime.now()
        if self.when == "midnight":
            return now.strftime("%Y-%m-%d")
        elif self.when == "hourly":
            return now.strftime("%Y-%m-%d-%H")
        else:
            return now.strftime("%Y-%m-%d")
    
    def _open_file(self):
        """打开日志文件"""
        date_str = self._get_date_str()
        filepath = self.filepath.with_suffix(f".{date_str}.log")
        
        if self._current_file:
            self._current_file.close()
        
        self._current_file = open(filepath, "a", encoding=self.encoding)
        self._current_date = date_str
        
        # 清理旧文件
        self._cleanup_old_files()
    
    def _cleanup_old_files(self):
        """清理旧日志文件"""
        # 获取所有日志文件
        pattern = re.compile(rf".*\.\d{{4}}-\d{{2}}-\d{{2}}.*\.log$")
        log_files = sorted(
            self.filepath.parent.glob("*.log"),
            key=lambda p: p.stat().st_mtime
        )
        
        # 删除超过数量的旧文件
        while len(log_files) > self.max_files:
            log_files[0].unlink()
            log_files.pop(0)
    
    def emit(self, record):
        """写入日志记录"""
        try:
            msg = self.format(record)
            
            with self._lock:
                # 检查是否需要轮转
                current_date = self._get_date_str()
                if current_date != self._current_date:
                    self._open_file()
                
                # 写入
                self._current_file.write(msg + "\n")
                self._current_file.flush()
                
        except Exception:
            self.handleError(record)
    
    def close(self):
        """关闭处理器"""
        if self._current_file:
            self._current_file.close()
        super().close()


class LogManager:
    """日志管理器"""
    
    def __init__(self, log_dir: str = "./logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._loggers: dict = {}
        self._lock = threading.Lock()
    
    def get_logger(
        self,
        name: str,
        level: int = logging.INFO,
        max_size_mb: int = 10,
        max_files: int = 5,
        rotation: str = "size",
        format_str: str = "[%(asctime)s] [%(levelname)s] %(message)s",
        date_format: str = "%Y-%m-%d %H:%M:%S"
    ) -> logging.Logger:
        """获取或创建日志记录器"""
        with self._lock:
            if name in self._loggers:
                return self._loggers[name]
            
            logger = logging.getLogger(name)
            logger.setLevel(level)
            
            # 创建进程专用日志目录
            process_log_dir = self.log_dir / name
            process_log_dir.mkdir(parents=True, exist_ok=True)
            
            # 文件处理器
            log_file = process_log_dir / f"{name}.log"
            
            if rotation == "time":
                handler = TimeRotatingFileHandler(
                    str(log_file),
                    max_files=max_files
                )
            else:
                handler = RotatingFileHandler(
                    str(log_file),
                    max_size_mb=max_size_mb,
                    max_files=max_files
                )
            
            handler.setFormatter(logging.Formatter(format_str, datefmt=date_format))
            logger.addHandler(handler)
            
            # 控制台处理器
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(logging.Formatter(format_str, datefmt=date_format))
            logger.addHandler(console_handler)
            
            self._loggers[name] = logger
            return logger
    
    def cleanup_old_logs(self, days: int = 30):
        """清理旧日志文件"""
        cutoff = datetime.now() - timedelta(days=days)
        
        for log_file in self.log_dir.rglob("*.log*"):
            if log_file.is_file():
                mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
                if mtime < cutoff:
                    log_file.unlink()
    
    def get_log_size(self, name: Optional[str] = None) -> int:
        """获取日志总大小"""
        if name:
            log_dir = self.log_dir / name
        else:
            log_dir = self.log_dir
        
        total_size = 0
        for log_file in log_dir.rglob("*.log*"):
            if log_file.is_file():
                total_size += log_file.stat().st_size
        
        return total_size
    
    def compress_old_logs(self, days: int = 7):
        """压缩旧日志文件"""
        cutoff = datetime.now() - timedelta(days=days)
        
        for log_file in self.log_dir.rglob("*.log"):
            if log_file.is_file() and not log_file.suffix == ".gz":
                mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
                if mtime < cutoff:
                    # 压缩文件
                    with open(log_file, "rb") as f_in:
                        with gzip.open(f"{log_file}.gz", "wb") as f_out:
                            shutil.copyfileobj(f_in, f_out)
                    
                    # 删除原文件
                    log_file.unlink()
