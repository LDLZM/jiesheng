@echo off
chcp 65001 >nul
echo ========================================
echo 结绳 (JieSheng) 打包工具
echo ========================================
echo.

REM 安装依赖
echo [1/4] 安装依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo 依赖安装失败!
    pause
    exit /b 1
)

REM 清理旧的构建文件
echo [2/4] 清理旧文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM 打包
echo [3/4] 打包中...
pyinstaller jiesheng.spec
if errorlevel 1 (
    echo 打包失败!
    pause
    exit /b 1
)

REM 完成
echo [4/4] 完成!
echo.
echo ========================================
echo 打包完成! exe文件位于: dist\JieSheng.exe
echo ========================================
echo.
pause
