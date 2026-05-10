#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Process Configuration Module
进程配置模块
"""

import json
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from enum import Enum
import hashlib


class RestartPolicyType(Enum):
    """重启策略类型"""
    NEVER = "never"  # 从不重启
    ON_FAILURE = "on_failure"  # 失败时重启
    ALWAYS = "always"  # 总是重启
    UNLESS_STOPPED = "unless_stopped"  # 除非手动停止


class LogRotationPolicy(Enum):
    """日志轮转策略"""
    SIZE = "size"  # 按大小轮转
    TIME = "time"  # 按时间轮转
    BOTH = "both"  # 同时按大小和时间


@dataclass
class ResourceLimits:
    """资源限制配置"""
    max_memory_mb: Optional[int] = None  # 最大内存(MB)
    max_cpu_percent: Optional[int] = None  # 最大CPU百分比
    max_open_files: Optional[int] = None  # 最大打开文件数
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ResourceLimits":
        return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})


@dataclass
class RestartConfig:
    """重启配置"""
    policy: RestartPolicyType = RestartPolicyType.ON_FAILURE
    max_retries: int = 5  # 最大重试次数
    retry_delay: float = 1.0  # 初始重试延迟(秒)
    max_delay: float = 60.0  # 最大延迟(秒)
    exponential_backoff: bool = True  # 是否使用指数退避
    success_threshold: int = 10  # 成功运行多少秒后重置重试计数
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["policy"] = self.policy.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RestartConfig":
        if "policy" in data and isinstance(data["policy"], str):
            data["policy"] = RestartPolicyType(data["policy"])
        return cls(**{k: v for k, v in data.items() if k != "policy" or hasattr(cls, "__dataclass_fields__")})


@dataclass
class LogConfig:
    """日志配置"""
    enabled: bool = True
    log_dir: str = "./logs"
    max_size_mb: int = 10  # 单个日志文件最大大小(MB)
    max_files: int = 5  # 保留的日志文件数量
    rotation_policy: LogRotationPolicy = LogRotationPolicy.SIZE
    rotation_time: str = "midnight"  # 时间轮转时间点
    format: str = "[%(asctime)s] [%(levelname)s] %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["rotation_policy"] = self.rotation_policy.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LogConfig":
        if "rotation_policy" in data and isinstance(data["rotation_policy"], str):
            data["rotation_policy"] = LogRotationPolicy(data["rotation_policy"])
        return cls(**{k: v for k, v in data.items() if hasattr(cls, "__dataclass_fields__")})


@dataclass
class ProcessConfig:
    """进程配置"""
    name: str  # 进程名称
    command: str  # 执行命令
    cwd: Optional[str] = None  # 工作目录
    env: Dict[str, str] = field(default_factory=dict)  # 环境变量
    args: List[str] = field(default_factory=list)  # 命令参数
    
    # 自动启动
    autostart: bool = True
    
    # 重启配置
    restart: RestartConfig = field(default_factory=RestartConfig)
    
    # 资源限制
    resources: Optional[ResourceLimits] = None
    
    # 日志配置
    logging: LogConfig = field(default_factory=LogConfig)
    
    # 健康检查
    health_check_enabled: bool = False
    health_check_interval: int = 30  # 健康检查间隔(秒)
    health_check_timeout: int = 5  # 健康检查超时(秒)
    
    # 进程组
    group: Optional[str] = None
    
    # 优先级 (越小越优先)
    priority: int = 0
    
    # 启动超时
    start_timeout: int = 30  # 启动超时(秒)
    
    # 停止信号和超时
    stop_signal: str = "TERM"
    stop_timeout: int = 10  # 停止超时(秒)
    
    # 用户和组 (Unix only)
    user: Optional[str] = None
    group_name: Optional[str] = None
    
    # 标签
    tags: List[str] = field(default_factory=list)
    
    # 元数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """初始化后处理"""
        if self.cwd is None:
            self.cwd = os.getcwd()
    
    @property
    def id(self) -> str:
        """生成唯一ID"""
        content = f"{self.name}:{self.command}:{self.cwd}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = {
            "name": self.name,
            "command": self.command,
            "cwd": self.cwd,
            "env": self.env,
            "args": self.args,
            "autostart": self.autostart,
            "restart": self.restart.to_dict(),
            "resources": self.resources.to_dict() if self.resources else None,
            "logging": self.logging.to_dict(),
            "health_check_enabled": self.health_check_enabled,
            "health_check_interval": self.health_check_interval,
            "health_check_timeout": self.health_check_timeout,
            "group": self.group,
            "priority": self.priority,
            "start_timeout": self.start_timeout,
            "stop_signal": self.stop_signal,
            "stop_timeout": self.stop_timeout,
            "user": self.user,
            "group_name": self.group_name,
            "tags": self.tags,
            "metadata": self.metadata,
        }
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProcessConfig":
        """从字典创建"""
        # 处理嵌套对象
        if "restart" in data and isinstance(data["restart"], dict):
            data["restart"] = RestartConfig.from_dict(data["restart"])
        if "resources" in data and isinstance(data["resources"], dict):
            data["resources"] = ResourceLimits.from_dict(data["resources"])
        if "logging" in data and isinstance(data["logging"], dict):
            data["logging"] = LogConfig.from_dict(data["logging"])
        
        # 过滤无效字段
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered_data = {k: v for k, v in data.items() if k in valid_fields}
        
        return cls(**filtered_data)
    
    def to_json(self, indent: int = 2) -> str:
        """转换为JSON字符串"""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)
    
    @classmethod
    def from_json(cls, json_str: str) -> "ProcessConfig":
        """从JSON字符串创建"""
        return cls.from_dict(json.loads(json_str))
    
    def save(self, filepath: str) -> None:
        """保存到文件"""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load(cls, filepath: str) -> "ProcessConfig":
        """从文件加载"""
        with open(filepath, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))
    
    def validate(self) -> List[str]:
        """验证配置，返回错误列表"""
        errors = []
        
        if not self.name:
            errors.append("Process name is required")
        if not self.command:
            errors.append("Command is required")
        if self.cwd and not os.path.isabs(self.cwd):
            errors.append(f"Working directory should be absolute path: {self.cwd}")
        if self.restart.max_retries < 0:
            errors.append("Max retries cannot be negative")
        if self.restart.retry_delay <= 0:
            errors.append("Retry delay must be positive")
        if self.resources and self.resources.max_memory_mb and self.resources.max_memory_mb <= 0:
            errors.append("Max memory must be positive")
        
        return errors


def load_config_file(filepath: str) -> List[ProcessConfig]:
    """从配置文件加载多个进程配置
    
    支持 JSON 和 YAML 格式
    """
    configs = []
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 尝试解析为JSON
    if filepath.endswith(".json"):
        data = json.loads(content)
    elif filepath.endswith((".yaml", ".yml")):
        try:
            import yaml
            data = yaml.safe_load(content)
        except ImportError:
            raise ImportError("PyYAML is required to load YAML config files. Install with: pip install pyyaml")
    else:
        # 默认尝试JSON
        data = json.loads(content)
    
    # 支持单个配置或配置列表
    if isinstance(data, list):
        for item in data:
            configs.append(ProcessConfig.from_dict(item))
    elif isinstance(data, dict):
        if "processes" in data:
            for item in data["processes"]:
                configs.append(ProcessConfig.from_dict(item))
        else:
            configs.append(ProcessConfig.from_dict(data))
    
    return configs
