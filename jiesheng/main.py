import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont

from jiesheng.gui.main_window import MainWindow
from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("结绳")
    app.setApplicationVersion("1.0.0")
    app.setStyle("Fusion")
    
    font = QFont("Microsoft YaHei", 9)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    
    logger.info("Application started")
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
