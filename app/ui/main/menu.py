import sqlite3
import sys
from pathlib import Path

from PyQt6 import QtWidgets, uic

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.ui.main.form import Form
from app.ui.shop.shoplist import ShopList
from app.ui.task.taskslist import TasksList
from app.ui.main.delete_item import DeleteItem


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

        self.content = QtWidgets.QWidget()
        uic.loadUi(str(UI_FILE), self.content)
        self.setCentralWidget(self.content)
        
        self.init_db()
        self.load_tasks()
        
        self.content.addButton.clicked.connect(self.open_form)
        self.content.deleteButton.clicked.connect(self.load_delete_item)
        self.content.tasksButton.clicked.connect(self.load_tasks)
        self.content.shopButton.clicked.connect(self.load_shop)

        self.form.update_tasks_signal.connect(self.load_tasks)
        self.form.update_shop_signal.connect(self.load_shop)
        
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
                item.change_data(x.points, x.text)
                item.delete_item_signal.connect(self.delete_item)
                self.content.tasksAndShopList.addWidget(item)
            
            self.content.deleteButton.setText("Cancel")
        else:
            if self.state == "tasks":
                self.load_tasks()
            else:
                self.load_shop()
            self.content.deleteButton.setText("Delete")
            
    def delete_item(self, item):
        if self.state == "tasks":
            with sqlite3.connect(self.tasks_db_path) as conn:
                conn.execute("DELETE FROM tasks WHERE id = ?", (int(item),))
                conn.commit()

            for x in self.tasks:
                if x.id == item:
                    self.tasks.remove(x)
        else:
            with sqlite3.connect(self.shop_db_path) as conn:
                            conn.execute("DELETE FROM shop WHERE id = ?", (int(item),))
                            conn.commit()

            for x in self.shop_items:
                if x.id == item:
                    self.shop_items.remove(x)

        self.load_delete_item()

    def clear_layout(self):
        layout = self.content.tasksAndShopList
        while layout.count():
            item = layout.takeAt(0)
            if item is not None and item.widget() is not None:
                item.widget().deleteLater()

    def load_tasks(self):
        
        self.form.change_state("tasks")
        self.change_state("tasks")
        
        with sqlite3.connect(self.tasks_db_path) as conn:
            tasks = list(conn.execute("SELECT * FROM tasks"))

        self.tasks.clear()
        self.clear_layout()

        for x in tasks:
            task = TasksList()
            task.change_data(x[2], x[1])
            task.id = x[0]
            task.text = x[1]
            task.points = x[2]
            self.tasks.append(task)
            task.change_points_signal.connect(self.change_points)
            self.content.tasksAndShopList.addWidget(task)

    def load_shop(self):
        
        self.form.change_state("shop")
        self.change_state("shop")
                
        with sqlite3.connect(self.shop_db_path) as conn:
            shop = list(conn.execute("SELECT * FROM shop"))
        
        self.shop_items.clear()
        self.clear_layout()
                
        for x in shop:
            shop_item = ShopList()
            shop_item.change_data(x[2], x[1])
            shop_item.id = x[0]
            shop_item.text = x[1]
            shop_item.points = x[2]
            self.shop_items.append(shop_item)
            shop_item.change_points_signal.connect(self.change_points)
            self.content.tasksAndShopList.addWidget(shop_item)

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
