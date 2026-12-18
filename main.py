import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from app.db import initialize_database
from app.ui import MainWindow

if __name__ == "__main__":
    initialize_database()
    app = QApplication(sys.argv)
    icon_path = Path(__file__).parent / "app.ico"
    app.setWindowIcon(QIcon(str(icon_path)))
    app.setApplicationName("工业机器人生产管理系统")
    window = MainWindow()
    window.setWindowIcon(QIcon(str(icon_path)))
    window.show()
    sys.exit(app.exec())
