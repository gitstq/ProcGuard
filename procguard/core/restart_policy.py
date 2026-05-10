#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Restart Policy Module
重启策略模块
"""

from dataclasses import dataclass
from typing import Optional
from enum import Enum
import time
import math


class RestartPolicyType(Enum):
    """重启策略类型"""
    NEVER = "never"
    ON_FAILURE = "on_failure"
    ALWAYS = "always"
    UNLESS_STOPPED = "unless_stopped"


@dataclass
class RestartPolicy:
    """重启策略"""
    policy_type: RestartPolicyType = RestartPolicyType.ON_FAILURE
    max_retries: int = 5
    initial_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True
    
    # 成功阈值
    success_threshold_seconds: float = 10.0
    
    # 内部状态
    _retry_count: int = 0
    _last_attempt_time: float = 0.0
    _success_start_time: float = 0.0
    
    def should_restart(self, exit_code: int, was_stopped: bool = False) -> bool:
        """判断是否应该重启"""
        if self.policy_type == RestartPolicyType.NEVER:
            return False
        
        if self.policy_type == RestartPolicyType.UNLESS_STOPPED and was_stopped:
            return False
        
        if self.policy_type == RestartPolicyType.ON_FAILURE and exit_code == 0:
            return False
        
        if self._retry_count >= self.max_retries:
            return False
        
        return True
    
    def get_delay(self) -> float:
        """获取下次重启延迟时间"""
        if self._retry_count == 0:
            return self.initial_delay
        
        # 指数退避
        delay = self.initial_delay * (self.exponential_base ** self._retry_count)
        delay = min(delay, self.max_delay)
        
        # 添加抖动
        if self.jitter:
            import random
            delay = delay * (0.5 + random.random())
        
        return delay
    
    def record_attempt(self):
        """记录重试尝试"""
        self._retry_count += 1
        self._last_attempt_time = time.time()
    
    def record_success(self):
        """记录成功启动"""
        self._success_start_time = time.time()
    
    def check_success_threshold(self) -> bool:
        """检查是否达到成功阈值"""
        if self._success_start_time == 0:
            return False
        
        elapsed = time.time() - self._success_start_time
        return elapsed >= self.success_threshold_seconds
    
    def reset(self):
        """重置重试计数"""
        self._retry_count = 0
        self._last_attempt_time = 0.0
        self._success_start_time = 0.0
    
    @property
    def retry_count(self) -> int:
        """当前重试次数"""
        return self._retry_count
    
    @property
    def remaining_retries(self) -> int:
        """剩余重试次数"""
        return max(0, self.max_retries - self._retry_count)


class BackoffStrategy:
    """退避策略基类"""
    
    def get_delay(self, attempt: int) -> float:
        raise NotImplementedError


class ExponentialBackoff(BackoffStrategy):
    """指数退避"""
    
    def __init__(
        self,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        base: float = 2.0,
        jitter: bool = True
    ):
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.base = base
        self.jitter = jitter
    
    def get_delay(self, attempt: int) -> float:
        delay = self.initial_delay * (self.base ** attempt)
        delay = min(delay, self.max_delay)
        
        if self.jitter:
            import random
            delay = delay * (0.5 + random.random() * 0.5)
        
        return delay


class LinearBackoff(BackoffStrategy):
    """线性退避"""
    
    def __init__(
        self,
        initial_delay: float = 1.0,
        increment: float = 1.0,
        max_delay: float = 60.0,
        jitter: bool = True
    ):
        self.initial_delay = initial_delay
        self.increment = increment
        self.max_delay = max_delay
        self.jitter = jitter
    
    def get_delay(self, attempt: int) -> float:
        delay = self.initial_delay + (self.increment * attempt)
        delay = min(delay, self.max_delay)
        
        if self.jitter:
            import random
            delay = delay * (0.5 + random.random() * 0.5)
        
        return delay


class FixedBackoff(BackoffStrategy):
    """固定延迟"""
    
    def __init__(self, delay: float = 5.0, jitter: bool = False):
        self.delay = delay
        self.jitter = jitter
    
    def get_delay(self, attempt: int) -> float:
        delay = self.delay
        
        if self.jitter:
            import random
            delay = delay * (0.5 + random.random() * 0.5)
        
        return delay


class FibonacciBackoff(BackoffStrategy):
    """斐波那契退避"""
    
    def __init__(
        self,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        jitter: bool = True
    ):
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.jitter = jitter
    
    def _fibonacci(self, n: int) -> int:
        """计算斐波那契数"""
        if n <= 1:
            return n
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        return b
    
    def get_delay(self, attempt: int) -> float:
        fib = self._fibonacci(attempt + 1)
        delay = self.initial_delay * fib
        delay = min(delay, self.max_delay)
        
        if self.jitter:
            import random
            delay = delay * (0.5 + random.random() * 0.5)
        
        return delay
