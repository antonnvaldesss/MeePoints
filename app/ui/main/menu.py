import sqlite3
import sys
from pathlib import Path

from PyQt6 import QtCore, QtWidgets, uic

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.ui.main.delete_item import DeleteItem
from app.ui.main.form import Form
from app.ui.main.popup import Popup
from app.ui.shop.shoplist import ShopList
from app.ui.task.taskslist import TasksList


class MainMenu(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.state = "tasks"
        self.tasks = []
        self.shop_items = []
        self.form = Form()
        self.current_user = ""
        self.current_points = 0.0

        self.setWindowTitle("MeePoints")
        self.resize(1000, 200)
        
        BASE_DIR = Path(__file__).resolve().parent
        UI_FILE  = BASE_DIR.parent / "qtdesigner" / "main" / "menu.ui"
        
        self.tasks_db_path = Path(__file__).resolve().parents[3] / "app" / "bd" / "tasks.db"
        self.shop_db_path = Path(__file__).resolve().parents[3] / "app" / "bd" / "shop.db"
        self.user_db_path = Path(__file__).resolve().parents[3] / "app" / "bd" / "users.db"
        self.bg_path = BASE_DIR.parent / "qtdesigner" / "assets" / "background" / "bg.png"

        self.content = QtWidgets.QWidget()
        uic.loadUi(str(UI_FILE), self.content)
        self.setCentralWidget(self.content)
        
        self.setObjectName("MainMenu")
        self.setStyleSheet(f"""
            QMainWindow#MainMenu {{
                background-image: url("{self.bg_path.as_posix()}") 0 0 0 0 stretch stretch;
            }}
        """)
        
        self.content.setObjectName("MenuContent")
        self.content.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground, True)
        self.content.setStyleSheet("""
            #MenuContent {
                background-color: rgba(0, 0, 0, 200);
            }
        """)
        
        self.init_db()
        self.load("tasks")

        self.content.addButton.clicked.connect(self.open_form)
        self.content.deleteButton.clicked.connect(self.load_delete_item)
        self.content.tasksButton.clicked.connect(lambda: self.load("tasks"))
        self.content.shopButton.clicked.connect(lambda: self.load("shop"))

        self.form.update_tasks_signal.connect(lambda: self.load("tasks"))
        self.form.update_shop_signal.connect(lambda: self.load("shop"))
        
        self.popup = Popup()
        
        # I want to see if I do something with more users so ignore this at the moment.
        # If it works it works.
        is_there_an_user = self.is_there_an_user()
        if is_there_an_user == False:
            self.create_user()
        else:
            self.load_user("test")
        
    def load_delete_item(self):
        self.clear_layout()
        if self.content.deleteButton.text() == "Delete":
            if self.state == "tasks":
                list = self.tasks
            else:
                list = self.shop_items

            for x in list:
                item = DeleteItem()
                item.id = x.id
                item.change_data(x.points_value, x.text_value)
                item.delete_item_signal.connect(self.delete_item)
                self.content.tasksAndShopList.addWidget(item)
            
            self.content.deleteButton.setText("Cancel")
        else:
            self.load()
            self.content.deleteButton.setText("Delete")
            
    def delete_item(self, item):
        if self.state == "tasks":
            route = self.tasks_db_path
            list = self.tasks
        else:
            route = self.shop_db_path
            list = self.shop_items

        with sqlite3.connect(route) as conn:
            conn.execute(f"DELETE FROM {self.state} WHERE id = ?", (int(item),))
            conn.commit()

        for x in list:
            if x.id == item:
                if self.state == "tasks":
                    self.tasks.remove(x)
                else:
                    self.shop_items.remove(x)

        self.load_delete_item()

    def clear_layout(self):
        layout = self.content.tasksAndShopList
        while layout.count():
            item = layout.takeAt(0)
            if item is not None and item.widget() is not None:
                item.widget().deleteLater()

    def load(self, target_state=None):
        if target_state is not None:
            self.state = target_state

        if self.state == "tasks":
            db_path = self.tasks_db_path
            target_list = self.tasks
            table_name = "tasks"
            widget_cls = TasksList
        else:
            db_path = self.shop_db_path
            target_list = self.shop_items
            table_name = "shop"
            widget_cls = ShopList

        self.form.change_state(self.state)

        with sqlite3.connect(db_path) as conn:
            rows = list(conn.execute(f"SELECT id, text, points FROM {table_name}"))

        self.clear_layout()
        target_list.clear()

        for row in rows:
            item_widget = widget_cls()
            item_widget.id = row[0]
            item_widget.text_value = row[1]
            item_widget.points_value = row[2]
            item_widget.change_data(row[2], row[1])
            if self.state == "tasks":
                item_widget.change_points_signal.connect(self.change_points)
            else:
                item_widget.change_points_signal.connect(self.buy_points)
            target_list.append(item_widget)
            self.content.tasksAndShopList.addWidget(item_widget)

    def open_form(self):
        self.form.show()
        
    def create_user(self):
        with sqlite3.connect(self.user_db_path) as conn:
            conn.execute("INSERT INTO users (user, points) values (?, ?)",
                         ("test", 0.0),)
            conn.commit()
        self.current_user = "test"
        self.current_points = 0.0
        
    def load_user(self, name):
        with sqlite3.connect(self.user_db_path) as conn:
            users = list(conn.execute("SELECT * FROM users"))
                        
            self.current_user = name
            self.current_points = users[0][2]
            
        self.content.points.setText(str(self.current_points))
    
    def is_there_an_user(self):
        with sqlite3.connect(self.user_db_path) as conn:
            users = list(conn.execute("SELECT * FROM users"))
        
        return users != []
        
    def change_state(self, state):
        self.state = state
        
    def change_points(self, points):
        self.current_points += points
        self.current_points = max(self.current_points, 0.0)
        
        self.current_points = round(self.current_points, 2)
        
        self.content.points.setText(str(self.current_points))
        
        with sqlite3.connect(self.user_db_path) as conn:
            conn.execute("UPDATE users SET points = ? WHERE user = ?",
                         (self.current_points, self.current_user))
            conn.commit()
        
    def buy_points(self, points):
        if (self.current_points + points) < 0:
            self.popup.show()
        else:
            self.current_points += points
            self.content.points.setText(str(self.current_points))
            with sqlite3.connect(self.user_db_path) as conn:
                conn.execute("UPDATE users SET points = ? WHERE user = ?",
                                (self.current_points, self.current_user))
                conn.commit()

    def init_db(self):
        with sqlite3.connect(self.tasks_db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    points REAL NOT NULL
                )
                """
            )
            conn.commit()
            
        with sqlite3.connect(self.shop_db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS shop (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                points REAL NOT NULL
                )
                """
            )
            conn.commit()
            
        with sqlite3.connect(self.user_db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user TEXT NOT NULL,
                points REAL NOT NULL
                )
                """
            )
            conn.commit()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = MainMenu()
    window.move(100, 0)
    window.show()

    app.exec()
