<p align="center">
  <a href="#english">English</a> | 
  <a href="#简体中文">简体中文</a> | 
  <a href="#繁體中文">繁體中文</a>
</p>

---

<a name="english"></a>
# 🛡️ ProcGuard

**Lightweight Process Guardian & Intelligent Monitor Engine**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-green?logo=opensourceinitiative&logoColor=white" alt="License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-orange?logo=npm&logoColor=white" alt="Dependencies">
  <img src="https://img.shields.io/badge/Platform-Cross--Platform-purple?logo=linux&logoColor=white" alt="Platform">
</p>

## 🎉 Introduction

**ProcGuard** is a lightweight, zero-dependency process management tool designed for developers and system administrators. It provides process daemonization, automatic restart, resource monitoring, log management, and a beautiful TUI dashboard - all in pure Python with no external dependencies.

### Why ProcGuard?

- 🔥 **Zero Dependencies**: Built entirely with Python standard library - no pip install hell
- 🚀 **Lightweight & Fast**: Minimal resource footprint, perfect for small servers and containers
- 🎨 **Beautiful TUI Dashboard**: Real-time process monitoring with keyboard navigation
- 🔄 **Smart Restart Policies**: Exponential backoff, max retries, success threshold detection
- 📊 **Resource Monitoring**: Track CPU, memory usage for each process
- 📝 **Log Management**: Automatic log rotation, size/time-based rotation policies
- ⚙️ **Flexible Configuration**: JSON/YAML config files, CLI commands, or Python API
- 🔌 **Cross-Platform**: Works on Linux, macOS, and Windows

## ✨ Core Features

### 🔄 Process Management
- **Auto Start**: Automatically start processes on launch
- **Smart Restart**: Configurable restart policies (never, on_failure, always, unless_stopped)
- **Exponential Backoff**: Intelligent retry delays to prevent rapid restart loops
- **Success Threshold**: Reset retry count after stable operation

### 📊 Resource Monitoring
- **CPU Usage Tracking**: Real-time CPU percentage monitoring
- **Memory Usage**: Track memory consumption per process
- **Process Status**: Visual status indicators (running, stopped, failed, etc.)

### 📝 Log Management
- **Automatic Rotation**: Size-based or time-based log rotation
- **Configurable Retention**: Set max file size and number of backup files
- **Structured Logging**: Timestamps, log levels, and process context

### 🎨 TUI Dashboard
- **Real-time Updates**: Live process status and resource usage
- **Keyboard Navigation**: j/k to navigate, s/x to start/stop, r to restart
- **Compact Mode**: Simplified view for smaller terminals

## 🚀 Quick Start

### Requirements
- Python 3.8 or higher
- No additional dependencies required!

### Installation

```bash
# Using pip
pip install procguard

# Or clone from source
git clone https://github.com/gitstq/ProcGuard.git
cd ProcGuard
pip install -e .
```

### Basic Usage

```bash
# Initialize a sample configuration
procguard init

# Add a new process
procguard add web-server "python -m http.server 8000" --autostart

# Start all processes
procguard start --all

# View process status
procguard status

# Launch TUI dashboard
procguard monitor

# View logs
procguard logs web-server --tail 50 --follow

# Stop a process
procguard stop --name web-server
```

## 📖 Detailed Usage Guide

### Configuration File

Create a `procguard.json` file:

```json
{
  "processes": [
    {
      "name": "web-server",
      "command": "python -m http.server 8000",
      "cwd": "/var/www",
      "autostart": true,
      "restart": {
        "policy": "on_failure",
        "max_retries": 5,
        "retry_delay": 1.0,
        "exponential_backoff": true
      },
      "logging": {
        "enabled": true,
        "max_size_mb": 10,
        "max_files": 5
      }
    }
  ]
}
```

### CLI Commands

| Command | Description |
|---------|-------------|
| `procguard init` | Create sample configuration file |
| `procguard add <name> <command>` | Add a new process |
| `procguard start --all` | Start all processes |
| `procguard start --name <name>` | Start specific process |
| `procguard stop --all` | Stop all processes |
| `procguard stop --name <name>` | Stop specific process |
| `procguard restart <name>` | Restart a process |
| `procguard status` | Show process status |
| `procguard list` | List all configured processes |
| `procguard monitor` | Launch TUI dashboard |
| `procguard logs <name>` | View process logs |

### TUI Dashboard Controls

| Key | Action |
|-----|--------|
| `j` / `↓` | Move selection down |
| `k` / `↑` | Move selection up |
| `s` | Start selected process |
| `x` | Stop selected process |
| `r` | Restart selected process |
| `a` | Start all processes |
| `z` | Stop all processes |
| `q` | Quit dashboard |

## 💡 Design Philosophy

ProcGuard was designed with these principles in mind:

1. **Simplicity First**: No complex setup, no database, no external services
2. **Zero Dependencies**: Use only Python standard library for maximum portability
3. **Developer Friendly**: Intuitive CLI, clear documentation, easy to extend
4. **Production Ready**: Proper error handling, logging, and graceful shutdown

### Future Roadmap

- [ ] Web-based dashboard
- [ ] Process grouping and dependencies
- [ ] Health check endpoints
- [ ] Email/Slack notifications
- [ ] Cluster mode support

## 📦 Deployment

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN pip install procguard
COPY procguard.json .
CMD ["procguard", "start", "--all"]
```

### Systemd (Linux)

```ini
[Unit]
Description=ProcGuard Process Manager
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/procguard monitor --config /etc/procguard.json
Restart=always

[Install]
WantedBy=multi-user.target
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
# 🛡️ ProcGuard

**轻量级进程守护与智能监控引擎**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white" alt="Python版本">
  <img src="https://img.shields.io/badge/许可证-MIT-green?logo=opensourceinitiative&logoColor=white" alt="许可证">
  <img src="https://img.shields.io/badge/依赖-零依赖-orange?logo=npm&logoColor=white" alt="依赖">
  <img src="https://img.shields.io/badge/平台-跨平台-purple?logo=linux&logoColor=white" alt="平台">
</p>

## 🎉 项目介绍

**ProcGuard** 是一款轻量级、零依赖的进程管理工具，专为开发者和系统管理员设计。它提供进程守护、自动重启、资源监控、日志管理和美观的TUI仪表盘——全部使用纯Python实现，无需任何外部依赖。

### 为什么选择 ProcGuard？

- 🔥 **零依赖**：完全使用Python标准库构建——告别pip安装地狱
- 🚀 **轻量高效**：资源占用极低，完美适配小型服务器和容器环境
- 🎨 **精美TUI仪表盘**：实时进程监控，支持键盘导航
- 🔄 **智能重启策略**：指数退避、最大重试次数、成功阈值检测
- 📊 **资源监控**：追踪每个进程的CPU、内存使用情况
- 📝 **日志管理**：自动日志轮转，支持按大小/时间轮转策略
- ⚙️ **灵活配置**：支持JSON/YAML配置文件、CLI命令或Python API
- 🔌 **跨平台**：支持Linux、macOS和Windows

## ✨ 核心特性

### 🔄 进程管理
- **自动启动**：启动时自动运行配置的进程
- **智能重启**：可配置重启策略（从不、失败时、总是、除非手动停止）
- **指数退避**：智能重试延迟，防止快速重启循环
- **成功阈值**：稳定运行后重置重试计数

### 📊 资源监控
- **CPU使用追踪**：实时CPU百分比监控
- **内存使用**：追踪每个进程的内存消耗
- **进程状态**：可视化状态指示器（运行中、已停止、失败等）

### 📝 日志管理
- **自动轮转**：按大小或时间轮转日志
- **可配置保留**：设置最大文件大小和备份数量
- **结构化日志**：时间戳、日志级别、进程上下文

### 🎨 TUI仪表盘
- **实时更新**：实时进程状态和资源使用
- **键盘导航**：j/k导航，s/x启动/停止，r重启
- **紧凑模式**：为小终端简化视图

## 🚀 快速开始

### 环境要求
- Python 3.8 或更高版本
- 无需额外依赖！

### 安装方式

```bash
# 使用pip安装
pip install procguard

# 或从源码克隆
git clone https://github.com/gitstq/ProcGuard.git
cd ProcGuard
pip install -e .
```

### 基本使用

```bash
# 初始化示例配置
procguard init

# 添加新进程
procguard add web-server "python -m http.server 8000" --autostart

# 启动所有进程
procguard start --all

# 查看进程状态
procguard status

# 启动TUI仪表盘
procguard monitor

# 查看日志
procguard logs web-server --tail 50 --follow

# 停止进程
procguard stop --name web-server
```

## 📖 详细使用指南

### 配置文件

创建 `procguard.json` 文件：

```json
{
  "processes": [
    {
      "name": "web-server",
      "command": "python -m http.server 8000",
      "cwd": "/var/www",
      "autostart": true,
      "restart": {
        "policy": "on_failure",
        "max_retries": 5,
        "retry_delay": 1.0,
        "exponential_backoff": true
      },
      "logging": {
        "enabled": true,
        "max_size_mb": 10,
        "max_files": 5
      }
    }
  ]
}
```

### CLI命令

| 命令 | 描述 |
|------|------|
| `procguard init` | 创建示例配置文件 |
| `procguard add <名称> <命令>` | 添加新进程 |
| `procguard start --all` | 启动所有进程 |
| `procguard start --name <名称>` | 启动指定进程 |
| `procguard stop --all` | 停止所有进程 |
| `procguard stop --name <名称>` | 停止指定进程 |
| `procguard restart <名称>` | 重启进程 |
| `procguard status` | 显示进程状态 |
| `procguard list` | 列出所有配置的进程 |
| `procguard monitor` | 启动TUI仪表盘 |
| `procguard logs <名称>` | 查看进程日志 |

### TUI仪表盘快捷键

| 按键 | 操作 |
|------|------|
| `j` / `↓` | 向下移动选择 |
| `k` / `↑` | 向上移动选择 |
| `s` | 启动选中进程 |
| `x` | 停止选中进程 |
| `r` | 重启选中进程 |
| `a` | 启动所有进程 |
| `z` | 停止所有进程 |
| `q` | 退出仪表盘 |

## 💡 设计理念

ProcGuard的设计遵循以下原则：

1. **简约优先**：无复杂配置，无数据库，无外部服务
2. **零依赖**：仅使用Python标准库，实现最大可移植性
3. **开发者友好**：直观的CLI，清晰的文档，易于扩展
4. **生产就绪**：完善的错误处理、日志记录和优雅关闭

### 未来规划

- [ ] Web仪表盘
- [ ] 进程分组和依赖关系
- [ ] 健康检查端点
- [ ] 邮件/Slack通知
- [ ] 集群模式支持

## 📦 部署指南

### Docker部署

```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN pip install procguard
COPY procguard.json .
CMD ["procguard", "start", "--all"]
```

### Systemd服务（Linux）

```ini
[Unit]
Description=ProcGuard进程管理器
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/procguard monitor --config /etc/procguard.json
Restart=always

[Install]
WantedBy=multi-user.target
```

## 🤝 贡献指南

欢迎贡献代码！请随时提交Pull Request。

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: 添加某个很棒的功能'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开Pull Request

## 📄 开源协议

本项目采用MIT协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
# 🛡️ ProcGuard

**輕量級進程守護與智能監控引擎**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white" alt="Python版本">
  <img src="https://img.shields.io/badge/授權條款-MIT-green?logo=opensourceinitiative&logoColor=white" alt="授權條款">
  <img src="https://img.shields.io/badge/依賴-零依賴-orange?logo=npm&logoColor=white" alt="依賴">
  <img src="https://img.shields.io/badge/平台-跨平台-purple?logo=linux&logoColor=white" alt="平台">
</p>

## 🎉 專案介紹

**ProcGuard** 是一款輕量級、零依賴的進程管理工具，專為開發者和系統管理員設計。它提供進程守護、自動重啟、資源監控、日誌管理和美觀的TUI儀表板——全部使用純Python實現，無需任何外部依賴。

### 為什麼選擇 ProcGuard？

- 🔥 **零依賴**：完全使用Python標準庫構建——告別pip安裝地獄
- 🚀 **輕量高效**：資源佔用極低，完美適配小型伺服器和容器環境
- 🎨 **精美TUI儀表板**：即時進程監控，支援鍵盤導航
- 🔄 **智能重啟策略**：指數退避、最大重試次數、成功閾值檢測
- 📊 **資源監控**：追蹤每個進程的CPU、記憶體使用情況
- 📝 **日誌管理**：自動日誌輪轉，支援按大小/時間輪轉策略
- ⚙️ **靈活配置**：支援JSON/YAML設定檔、CLI命令或Python API
- 🔌 **跨平台**：支援Linux、macOS和Windows

## ✨ 核心特性

### 🔄 進程管理
- **自動啟動**：啟動時自動執行配置的進程
- **智能重啟**：可配置重啟策略（從不、失敗時、總是、除非手動停止）
- **指數退避**：智能重試延遲，防止快速重啟循環
- **成功閾值**：穩定執行後重置重試計數

### 📊 資源監控
- **CPU使用追蹤**：即時CPU百分比監控
- **記憶體使用**：追蹤每個進程的記憶體消耗
- **進程狀態**：視覺化狀態指示器（執行中、已停止、失敗等）

### 📝 日誌管理
- **自動輪轉**：按大小或時間輪轉日誌
- **可配置保留**：設定最大檔案大小和備份數量
- **結構化日誌**：時間戳、日誌級別、進程上下文

### 🎨 TUI儀表板
- **即時更新**：即時進程狀態和資源使用
- **鍵盤導航**：j/k導航，s/x啟動/停止，r重啟
- **緊湊模式**：為小終端簡化視圖

## 🚀 快速開始

### 環境要求
- Python 3.8 或更高版本
- 無需額外依賴！

### 安裝方式

```bash
# 使用pip安裝
pip install procguard

# 或從原始碼克隆
git clone https://github.com/gitstq/ProcGuard.git
cd ProcGuard
pip install -e .
```

### 基本使用

```bash
# 初始化範例配置
procguard init

# 添加新進程
procguard add web-server "python -m http.server 8000" --autostart

# 啟動所有進程
procguard start --all

# 查看進程狀態
procguard status

# 啟動TUI儀表板
procguard monitor

# 查看日誌
procguard logs web-server --tail 50 --follow

# 停止進程
procguard stop --name web-server
```

## 📖 詳細使用指南

### 配置檔案

建立 `procguard.json` 檔案：

```json
{
  "processes": [
    {
      "name": "web-server",
      "command": "python -m http.server 8000",
      "cwd": "/var/www",
      "autostart": true,
      "restart": {
        "policy": "on_failure",
        "max_retries": 5,
        "retry_delay": 1.0,
        "exponential_backoff": true
      },
      "logging": {
        "enabled": true,
        "max_size_mb": 10,
        "max_files": 5
      }
    }
  ]
}
```

### CLI命令

| 命令 | 描述 |
|------|------|
| `procguard init` | 建立範例配置檔案 |
| `procguard add <名稱> <命令>` | 添加新進程 |
| `procguard start --all` | 啟動所有進程 |
| `procguard start --name <名稱>` | 啟動指定進程 |
| `procguard stop --all` | 停止所有進程 |
| `procguard stop --name <名稱>` | 停止指定進程 |
| `procguard restart <名稱>` | 重啟進程 |
| `procguard status` | 顯示進程狀態 |
| `procguard list` | 列出所有配置的進程 |
| `procguard monitor` | 啟動TUI儀表板 |
| `procguard logs <名稱>` | 查看進程日誌 |

### TUI儀表板快速鍵

| 按鍵 | 操作 |
|------|------|
| `j` / `↓` | 向下移動選擇 |
| `k` / `↑` | 向上移動選擇 |
| `s` | 啟動選中進程 |
| `x` | 停止選中進程 |
| `r` | 重啟選中進程 |
| `a` | 啟動所有進程 |
| `z` | 停止所有進程 |
| `q` | 退出儀表板 |

## 💡 設計理念

ProcGuard的設計遵循以下原則：

1. **簡約優先**：無複雜配置，無資料庫，無外部服務
2. **零依賴**：僅使用Python標準庫，實現最大可移植性
3. **開發者友好**：直觀的CLI，清晰的文檔，易於擴展
4. **生產就緒**：完善的錯誤處理、日誌記錄和優雅關閉

### 未來規劃

- [ ] Web儀表板
- [ ] 進程分組和依賴關係
- [ ] 健康檢查端點
- [ ] 郵件/Slack通知
- [ ] 叢集模式支援

## 📦 部署指南

### Docker部署

```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN pip install procguard
COPY procguard.json .
CMD ["procguard", "start", "--all"]
```

### Systemd服務（Linux）

```ini
[Unit]
Description=ProcGuard進程管理器
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/procguard monitor --config /etc/procguard.json
Restart=always

[Install]
WantedBy=multi-user.target
```

## 🤝 貢獻指南

歡迎貢獻程式碼！請隨時提交Pull Request。

1. Fork本倉庫
2. 建立特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'feat: 添加某個很棒的功能'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟Pull Request

## 📄 開源授權

本專案採用MIT授權條款開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  Made with ❤️ by ProcGuard Team
</p>
