import sqlite3
import sys
from pathlib import Path

from PyQt6 import QtCore, QtWidgets, uic

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

class Popup(QtWidgets.QMainWindow):
    
    confirm_signal = QtCore.pyqtSignal()
    
    def __init__(self):
        super().__init__()
        
        self.state = "tasks"

        self.setWindowTitle("MeePoints")
        
        BASE_DIR = Path(__file__).resolve().parent
        UI_FILE  = BASE_DIR.parent / "qtdesigner" / "shop" / "popup.ui"

        self.content = QtWidgets.QWidget()
        uic.loadUi(str(UI_FILE), self.content)
        self.setCentralWidget(self.content)
        
        self.content.noButton.clicked.connect(self.close_popup)
        self.content.yesButton.clicked.connect(self.confirm)
        
    def close_popup(self):
        self.hide()
        
    def confirm(self):
        self.confirm_signal.emit()
        self.close_popup()
        
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = Popup()
    window.show()

    app.exec()
