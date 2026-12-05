from PyQt6 import QtWidgets, QtCore, uic
from pathlib import Path
import sys

class TasksList(QtWidgets.QWidget):
    
    change_points_signal = QtCore.pyqtSignal(float)
    
    def __init__(self):
        super().__init__()
        
        self.id = 0
        self.text_value = ""
        self.points_value = 0
        
        BASE_DIR = Path(__file__).resolve().parent
        UI_FILE  = BASE_DIR.parent / "qtdesigner" / "task" / "task.ui"
        
        uic.loadUi(str(UI_FILE), self)
        
        self.addPointsButton.clicked.connect(lambda: self.change_points("add"))
        self.subPointsButton.clicked.connect(self.change_points)
        
    def change_data(self, points, text):
        self.points_value = float(points)
        self.text_value = str(text)
        self.points.setText(str(points))
        self.text.setText(str(text))
    
    def change_points(self, type=""):
        if type == "add":
            points_to_add = float(self.points.text())
        else:
            points_to_add = -float(self.points.text())
        self.change_points_signal.emit(points_to_add)
            

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = TasksList()
    window.show()

    app.exec()
