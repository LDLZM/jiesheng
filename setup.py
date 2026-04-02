from setuptools import setup, find_packages
from pathlib import Path

README_PATH = Path(__file__).parent / "README.md"
long_description = ""
if README_PATH.exists():
    long_description = README_PATH.read_text(encoding="utf-8")

setup(
    name="jiesheng",
    version="1.0.0",
    author="JieSheng Team",
    author_email="jiesheng@example.com",
    description="结绳 - Windows操作录制与回放工具",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/jiesheng/jiesheng",
    packages=find_packages(),
    include_package_data=True,
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: System :: Automation",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=[
        "pynput>=1.7.6",
        "pywin32>=306",
        "PyQt5>=5.15.10",
        "PyQt-Fluent-Widgets>=5.0.0",
        "mss>=10.0.0",
        "opencv-python>=4.8.0",
        "numpy>=1.24.0",
        "APScheduler>=6.0.0",
    ],
    entry_points={
        "console_scripts": [
            "jiesheng=jiesheng.main:main",
        ],
        "gui_scripts": [
            "jiesheng-gui=jiesheng.main:main",
        ],
    },
    package_data={
        "jiesheng": [
            "gui/styles/*.qss",
        ],
    },
    data_files=[
        ("", ["requirements.txt"]),
    ],
)
