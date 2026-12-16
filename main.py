import sys
from PyQt6.QtWidgets import QApplication
from app.db import initialize_database
from app.ui import MainWindow

if __name__ == "__main__":
    initialize_database()
    app = QApplication(sys.argv)
    app.setApplicationName("工业机器人生产管理系统")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
