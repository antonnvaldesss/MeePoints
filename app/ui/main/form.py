import sqlite3
import sys
from pathlib import Path

from PyQt6 import QtCore, QtWidgets, uic

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

class Form(QtWidgets.QMainWindow):
    
    update_tasks_signal = QtCore.pyqtSignal()
    update_shop_signal = QtCore.pyqtSignal()
    
    def __init__(self):
        super().__init__()
        
        self.state = "tasks"

        self.setWindowTitle("MeePoints")
        
        BASE_DIR = Path(__file__).resolve().parent
        UI_FILE  = BASE_DIR.parent / "qtdesigner" / "main" / "form.ui"

        self.content = QtWidgets.QWidget()
        uic.loadUi(str(UI_FILE), self.content)
        self.setCentralWidget(self.content)
        
        self.content.cancelButton.clicked.connect(self.close_form)
        self.content.addButton.clicked.connect(self.save_data)
        
    def close_form(self):
        self.hide()
        
    def save_data(self):
        valid_data = self.check_data()
        
        if self.state == "tasks":
            db_path = Path(__file__).resolve().parents[3] / "app" / "bd" / "tasks.db"
        else:
            db_path = Path(__file__).resolve().parents[3] / "app" / "bd" / "shop.db"

        if valid_data:
            text = self.content.textEdit.toPlainText()
            points = float(self.content.pointsEdit.toPlainText().replace("\n", ""))
            
            with sqlite3.connect(db_path) as conn:
                conn.execute(f"INSERT INTO {self.state} (text, points) values (?, ?)",
                             (text, points),)
                conn.commit()
        else:
            return
        
        self.content.textEdit.setText("")
        self.content.pointsEdit.setText("")
        
        if self.state == "tasks":
            self.update_tasks_signal.emit()
        else:
            self.update_shop_signal.emit()
        
        self.close_form()

    def check_data(self):
        text = self.content.textEdit.toPlainText()
        points = self.content.pointsEdit.toPlainText()
                
        try:
            if text == "":
                self.content.errorMessage.setText("Invalid description (can't be empty)")
                return False
            else:
                self.content.errorMessage.setText("")
                            
            points = float(points)

        except ValueError:
            self.content.errorMessage.setText("Invalid points (not a number or invalid format, " +
                                              "change ',' with '.')")
            return False
        
        return True

    def change_state(self, state):
        self.state = state

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = Form()
    window.show()

    app.exec()
