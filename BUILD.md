# 结绳 (JieSheng) 打包指南

## 快捷键

| 按键 | 功能 |
|------|------|
| F9 | 开始录制 |
| Ctrl+Q | 停止录制 |
| F10 | 播放选中录制 |
| F11 | 导出脚本 |
| Esc | 停止播放 |

---

## 打包方法

### 方法1: 命令行

在PowerShell中按顺序执行：

```powershell
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
.\venv\Scripts\activate

# 3. 安装依赖
pip install pynput pywin32 PyQt5 mss opencv-python numpy APScheduler pyinstaller

# 4. 打包 (单文件)
pyinstaller jiesheng/main.py --name JieSheng --onefile --windowed

# 5. 查看结果
dir dist
```

### 方法2: 一键执行

复制下面整段命令，粘贴到PowerShell中运行：

```powershell
python -m venv venv; .\venv\Scripts\activate; pip install pynput pywin32 PyQt5 mss opencv-python numpy APScheduler pyinstaller; pyinstaller jiesheng/main.py --name JieSheng --onefile --windowed; dir dist
```

---

## 打包完成后

exe文件位置: `dist\JieSheng.exe`

运行需要管理员权限！
