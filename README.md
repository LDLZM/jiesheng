# 结绳 (JieSheng) - Windows Macro Recorder

[English](#english) | [中文](#中文)

---

## English

JieSheng (结绳) is a powerful Windows macro recorder that captures all your keyboard and mouse operations and allows you to replay them exactly as recorded. Built with Python and PyQt5.

### Features

- **Complete Recording**: Capture keyboard, mouse clicks, movements, and scroll events
- **Precise Playback**: Replay operations with resolution adaptation
- **Export Options**: Save as JSON (.rec) or export to editable Python scripts
- **Screen Recording**: Record screen while capturing macro operations
- **Scheduled Tasks**: Schedule macro playback at specific times
- **Customizable Shortcuts**: Configure your own hotkeys
- **Visual Preview**: Real-time keyboard and mouse visualization during recording/playback
- **Modern UI**: Clean PyQt5 interface

### Requirements

- Windows 10/11
- Python 3.8+
- Administrator privileges (for global input capture)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/jiesheng.git
cd jiesheng

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Usage

```bash
# Run the application
python jiesheng/main.py
```

**Default Shortcuts:**
- `F9` - Start Recording
- `Ctrl+Q` - Stop Recording  
- `F10` - Start Playback
- `F11` - Export Script
- `Escape` - Stop Playback

### Build Executable

```bash
pyinstaller jiesheng.spec --clean
```

The executable will be created in `dist/JieSheng.exe`

### Project Structure

```
jiesheng/
├── jiesheng/              # Main package
│   ├── core/             # Core modules (capture, playback, etc.)
│   ├── gui/              # PyQt5 GUI components
│   └── utils/            # Utilities
├── recordings/            # Saved recordings (.json)
├── scripts/               # Exported Python scripts
├── videos/                # Screen recordings
├── requirements.txt
└── jiesheng.spec         # PyInstaller config
```

### License

MIT License

---

## 中文

结绳 (JieSheng) 是一个强大的 Windows 宏录制器，可以捕获您的所有键盘和鼠标操作，并让您精确回放记录的内容。基于 Python 和 PyQt5 构建。

### 功能特点

- **完整录制**: 捕获键盘、鼠标点击、移动和滚动事件
- **精确回放**: 支持分辨率自适应的操作回放
- **导出选项**: 保存为 JSON 格式 (.rec) 或导出为可编辑的 Python 脚本
- **屏幕录制**: 录制宏操作时同步录制屏幕
- **定时任务**: 定时执行宏 playback
- **自定义快捷键**: 配置您自己的热键
- **可视化预览**: 录制/回放时实时显示键盘和鼠标状态
- **现代 UI**: 简洁的 PyQt5 界面

### 系统要求

- Windows 10/11
- Python 3.8+
- 需要管理员权限（用于全局输入捕获）

### 安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/jiesheng.git
cd jiesheng

# 创建虚拟环境
python -m venv venv
.\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 使用方法

```bash
# 运行应用程序
python jiesheng/main.py
```

**默认快捷键:**
- `F9` - 开始录制
- `Ctrl+Q` - 停止录制
- `F10` - 开始回放
- `F11` - 导出脚本
- `Escape` - 停止回放

### 打包为可执行文件

```bash
pyinstaller jiesheng.spec --clean
```

可执行文件将生成在 `dist/JieSheng.exe`

### 项目结构

```
jiesheng/
├── jiesheng/              # 主包
│   ├── core/             # 核心模块（捕获、回放等）
│   ├── gui/              # PyQt5 GUI 组件
│   └── utils/            # 工具类
├── recordings/            # 保存的录制文件 (.json)
├── scripts/               # 导出的 Python 脚本
├── videos/                # 屏幕录制
├── requirements.txt
└── jiesheng.spec         # PyInstaller 配置
```

### 许可证

MIT 许可证
