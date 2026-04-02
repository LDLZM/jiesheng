echo ========================================
echo 结绳 (JieSheng) 打包
echo ========================================
echo.

echo [1/5] 创建虚拟环境...
python -m venv venv
echo.

echo [2/5] 激活环境...
call venv\Scripts\activate.bat
echo.

echo [3/5] 安装依赖...
pip install pynput pywin32 PyQt5 mss opencv-python numpy APScheduler pyinstaller
echo.

echo [4/5] 打包...
pyinstaller jiesheng.spec --clean
echo.

echo [5/5] 完成!
dir dist\*.exe
echo.

pause
