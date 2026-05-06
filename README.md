# 🌌 Cyberpunk Schedule Manager

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Platform: Windows | Linux](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey.svg)]()

一款基于 PyQt6 开发的赛博朋克风格日程管理工具，支持 GitHub Gist 云端同步，拥有流畅的交互动画与多主题切换。

[English Version](README_EN.md)

## ✨ 特性

- **🎨 赛博朋克美学**：霓虹配色、无边框设计、毛玻璃感 UI（Translucent Background）。
- **🔄 云端同步**：通过 GitHub Gist 实现跨设备数据同步，保护隐私且无需部署数据库。
- **🎭 动态主题**：预设暗夜蓝、霓虹粉、黑客、黑客帝国等多款主题。
- **🚀 流畅体验**：全局使用“微软雅黑”字体，内置 OutCubic 缓动曲线动画。
- **📍 系统集成**：支持最小化至系统托盘，后台常驻运行。
- **📅 高级日程**：支持跨天日程显示、自定义紧急程度类型。

## 📸 预览

![应用预览](readme/preview.png)

## 🛠️ 快速开始

### 预选要求
- Python 3.10+
- `pip install PyQt6 requests pyinstaller`

### 运行
```bash
python src/main.py
```

### 配置云端同步
1. 前往 GitHub 设置生成 [Personal Access Token](https://github.com/settings/tokens)。
2. 在软件设置中输入 Token。
3. 软件将自动创建并关联 Gist ID。

## 📦 打包指南

### Windows (EXE + Installer)
使用内置脚本一键打包：
```powershell
python automate_all.py
```
打包结果见 `dist/ScheduleManager.exe` 及 `dist-installer/`。

### Linux (DEB / RPM)
由于需要 Linux 环境工具链，推荐使用 Docker：
```bash
# 构建 Docker 镜像
docker build -t schedule-manager-builder -f Dockerfile.linux .

# 运行并提取包文件
docker run --rm -v ${PWD}/dist:/app/dist schedule-manager-builder
```

## 📂 项目结构

```text
Schedule-Manager/
├── src/                # 源代码 (PyQt6 logic)
├── resources/          # 图标、样式素材 (待整理)
├── dist/               # 打包输出二进制
├── dist-installer/     # Windows 安装程序
├── automate_all.py     # Windows 自动化构建脚本
└── Dockerfile.linux    # Linux (DEB/RPM) 构建环境
```

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 协议。
