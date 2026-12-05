from PyQt6 import QtWidgets, QtCore, uic
from pathlib import Path
import sys

class DeleteItem(QtWidgets.QWidget):
    
    delete_item_signal = QtCore.pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        
        self.id = 0
        
        BASE_DIR = Path(__file__).resolve().parent
        UI_FILE  = BASE_DIR.parent / "qtdesigner" / "main" / "delete.ui"
        
        uic.loadUi(str(UI_FILE), self)
        
        self.deleteButton.clicked.connect(self.delete_item)
        
    def change_data(self, points, text):
        self.points.setText(str(points))
        self.text.setText(str(text))
        
    def delete_item(self):
        self.delete_item_signal.emit(self.id)
            

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = DeleteItem()
    window.show()

    app.exec()
