import sys
from pathlib import Path

from PyQt6 import QtWidgets

# Garantiza que la carpeta raíz del proyecto esté en sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.ui.main.menu import MainMenu

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = MainMenu()
    window.move(100, 0)
    window.show()

    app.exec()
