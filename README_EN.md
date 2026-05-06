# 🌌 Cyberpunk Schedule Manager (English version)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

A Cyberpunk-style schedule management tool based on PyQt6, supporting GitHub Gist cloud synchronization with smooth interactive animations and multi-theme switching.

[中文版本 (Chinese Version)](README.md)

## ✨ Features

- **🎨 Cyberpunk Aesthetics**: Neon colors, frameless design, and glassmorphism UI.
- **🔄 Cloud Sync**: Sync data across devices via GitHub Gist.
- **🎭 Dynamic Themes**: Pre-set Night Blue, Neon Pink, Hacker Green, and Matrix themes.
- **🚀 Smooth Experience**: Global use of high-quality fonts and OutCubic easing animations.
- **📍 System Integration**: Supports "minimize to tray" and background running.
- **📅 Advanced Tasks**: Supports multi-day schedules (cross-day tasks) and custom importance levels.

## 📸 Preview

![App Preview](readme/preview.png)

## 🛠️ Quick Start

### Prerequisites
- Python 3.10+
- `pip install PyQt6 requests`

### Run
```bash
python src/main.py
```

### Configure Cloud Sync
1. Go to GitHub to generate a [Personal Access Token](https://github.com/settings/tokens).
2. Enter the Token in the application settings.
3. The app will automatically create and link a Gist ID.

## 📦 Packaging

### Windows (EXE + Installer)
One-click packaging via automation script:
```powershell
python automate_all.py
```
Check `dist/` and `dist-installer/` for outputs.

## 📄 License

This project is licensed under the [MIT License](LICENSE).
