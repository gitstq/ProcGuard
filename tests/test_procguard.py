#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ProcGuard Tests
"""

import os
import sys
import time
import json
import tempfile
import unittest
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from procguard.core import (
    ProcessConfig,
    ProcessManager,
    ProcessStatus,
    RestartPolicyType,
    ResourceLimits,
    RestartConfig,
    LogConfig,
)


class TestProcessConfig(unittest.TestCase):
    """测试进程配置"""
    
    def test_create_config(self):
        """测试创建配置"""
        config = ProcessConfig(
            name="test-process",
            command="echo hello",
        )
        
        self.assertEqual(config.name, "test-process")
        self.assertEqual(config.command, "echo hello")
        self.assertTrue(config.autostart)
        self.assertIsNotNone(config.id)
    
    def test_config_to_dict(self):
        """测试配置转字典"""
        config = ProcessConfig(
            name="test",
            command="python -m http.server",
            cwd="/tmp",
            autostart=False,
        )
        
        data = config.to_dict()
        
        self.assertEqual(data["name"], "test")
        self.assertEqual(data["command"], "python -m http.server")
        self.assertEqual(data["cwd"], "/tmp")
        self.assertFalse(data["autostart"])
    
    def test_config_from_dict(self):
        """测试从字典创建配置"""
        data = {
            "name": "test",
            "command": "echo test",
            "cwd": "/tmp",
            "autostart": True,
        }
        
        config = ProcessConfig.from_dict(data)
        
        self.assertEqual(config.name, "test")
        self.assertEqual(config.command, "echo test")
        self.assertEqual(config.cwd, "/tmp")
    
    def test_config_validation(self):
        """测试配置验证"""
        # 有效配置
        config = ProcessConfig(name="test", command="echo test")
        errors = config.validate()
        self.assertEqual(len(errors), 0)
        
        # 无效配置 - 缺少名称
        config = ProcessConfig(name="", command="echo test")
        errors = config.validate()
        self.assertGreater(len(errors), 0)
    
    def test_config_save_load(self):
        """测试配置保存和加载"""
        config = ProcessConfig(
            name="test",
            command="python -m http.server",
            cwd="/tmp",
        )
        
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            config.save(f.name)
            loaded = ProcessConfig.load(f.name)
            os.unlink(f.name)
        
        self.assertEqual(loaded.name, config.name)
        self.assertEqual(loaded.command, config.command)


class TestProcessManager(unittest.TestCase):
    """测试进程管理器"""
    
    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.manager = ProcessManager(self.temp_dir)
    
    def tearDown(self):
        """清理测试环境"""
        self.manager.stop_all()
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_add_process(self):
        """测试添加进程"""
        config = ProcessConfig(
            name="test-process",
            command="echo hello",
        )
        
        process_id = self.manager.add_process(config)
        
        self.assertIsNotNone(process_id)
        self.assertIn(process_id, self.manager.processes)
    
    def test_start_stop_process(self):
        """测试启动和停止进程"""
        config = ProcessConfig(
            name="test",
            command="sleep 10",
            restart=RestartConfig(
                policy=RestartPolicyType.NEVER,
            ),
        )
        
        process_id = self.manager.add_process(config)
        
        # 启动
        result = self.manager.start(process_id)
        self.assertTrue(result)
        
        info = self.manager.get_status(process_id)
        self.assertEqual(info.status, ProcessStatus.RUNNING)
        
        # 停止
        result = self.manager.stop(process_id)
        self.assertTrue(result)
        
        info = self.manager.get_status(process_id)
        self.assertEqual(info.status, ProcessStatus.STOPPED)
    
    def test_remove_process(self):
        """测试移除进程"""
        config = ProcessConfig(name="test", command="echo test")
        process_id = self.manager.add_process(config)
        
        self.assertIn(process_id, self.manager.processes)
        
        result = self.manager.remove_process(process_id)
        self.assertTrue(result)
        self.assertNotIn(process_id, self.manager.processes)
    
    def test_get_all_status(self):
        """测试获取所有状态"""
        configs = [
            ProcessConfig(name="test1", command="echo test1"),
            ProcessConfig(name="test2", command="echo test2"),
        ]
        
        for config in configs:
            self.manager.add_process(config)
        
        status = self.manager.get_all_status()
        
        self.assertEqual(len(status), 2)


class TestRestartPolicy(unittest.TestCase):
    """测试重启策略"""
    
    def test_restart_policy_types(self):
        """测试重启策略类型"""
        self.assertEqual(RestartPolicyType.NEVER.value, "never")
        self.assertEqual(RestartPolicyType.ON_FAILURE.value, "on_failure")
        self.assertEqual(RestartPolicyType.ALWAYS.value, "always")
        self.assertEqual(RestartPolicyType.UNLESS_STOPPED.value, "unless_stopped")
    
    def test_restart_config(self):
        """测试重启配置"""
        config = RestartConfig(
            policy=RestartPolicyType.ON_FAILURE,
            max_retries=3,
            retry_delay=2.0,
        )
        
        self.assertEqual(config.policy, RestartPolicyType.ON_FAILURE)
        self.assertEqual(config.max_retries, 3)
        self.assertEqual(config.retry_delay, 2.0)


class TestResourceLimits(unittest.TestCase):
    """测试资源限制"""
    
    def test_resource_limits(self):
        """测试资源限制配置"""
        limits = ResourceLimits(
            max_memory_mb=512,
            max_cpu_percent=50,
            max_open_files=1024,
        )
        
        self.assertEqual(limits.max_memory_mb, 512)
        self.assertEqual(limits.max_cpu_percent, 50)
        self.assertEqual(limits.max_open_files, 1024)


class TestLogConfig(unittest.TestCase):
    """测试日志配置"""
    
    def test_log_config(self):
        """测试日志配置"""
        config = LogConfig(
            enabled=True,
            log_dir="/var/log/test",
            max_size_mb=20,
            max_files=10,
        )
        
        self.assertTrue(config.enabled)
        self.assertEqual(config.log_dir, "/var/log/test")
        self.assertEqual(config.max_size_mb, 20)
        self.assertEqual(config.max_files, 10)


if __name__ == "__main__":
    unittest.main()
