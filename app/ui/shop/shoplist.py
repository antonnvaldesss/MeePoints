import sys
from pathlib import Path

from PyQt6 import QtCore, QtWidgets, uic

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.ui.shop.popup import Popup


class ShopList(QtWidgets.QWidget):
    
    change_points_signal = QtCore.pyqtSignal(float)
    
    def __init__(self):
        super().__init__()
        
        self.popup = Popup()
        
        self.id = 0
        self.text_value = ""
        self.points_value = 0
        
        BASE_DIR = Path(__file__).resolve().parent
        UI_FILE  = BASE_DIR.parent / "qtdesigner" / "shop" / "shop.ui"
        
        uic.loadUi(str(UI_FILE), self)
        
        self.buyButton.clicked.connect(self.confirm_popup)
        self.popup.confirm_signal.connect(self.change_points)
        
    def change_data(self, points, text):
        self.points_value = float(points)
        self.text_value = str(text)
        self.points.setText(str(points))
        self.text.setText(str(text))
    
    def confirm_popup(self):
        self.popup.content.confirmText.setText(f"Are you sure you want to buy {self.text_value}?")
        self.popup.show()
    
    def change_points(self):
        points_to_subtract = -float(self.points.text())
        self.change_points_signal.emit(points_to_subtract)
            

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = ShopList()
    window.show()

    app.exec()
