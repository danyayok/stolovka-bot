import sqlite3
from datetime import datetime


class Database:
    def __init__(self, db_name='lunch_bot.db'):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Таблица пользователей
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                role TEXT DEFAULT 'employee',
                menu_type TEXT DEFAULT 'regular',
                allergies TEXT DEFAULT '',
                food_suggestions TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Таблица склада
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS warehouse (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                weight REAL NOT NULL,
                unit TEXT NOT NULL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Таблица инфраструктуры
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS infrastructure (
                id INTEGER PRIMARY KEY,
                electricity BOOLEAN DEFAULT 1,
                water BOOLEAN DEFAULT 1,
                last_checked TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self.cursor.execute('''
            INSERT OR IGNORE INTO infrastructure (id, electricity, water) 
            VALUES (1, 1, 1)
        ''')

        self.conn.commit()

    # Методы для пользователей
    def add_user(self, user_id, role='employee'):
        self.cursor.execute(
            'INSERT OR IGNORE INTO users (id, role) VALUES (?, ?)',
            (user_id, role)
        )
        self.conn.commit()

    def get_user(self, user_id):
        self.cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        return self.cursor.fetchone()

    def update_user_role(self, user_id, role):
        self.cursor.execute(
            'UPDATE users SET role = ? WHERE id = ?',
            (role, user_id)
        )
        self.conn.commit()

    def update_user_allergies(self, user_id, allergies):
        self.cursor.execute(
            'UPDATE users SET allergies = ? WHERE id = ?',
            (allergies, user_id)
        )
        self.conn.commit()

    def update_user_menu_type(self, user_id, menu_type):
        self.cursor.execute(
            'UPDATE users SET menu_type = ? WHERE id = ?',
            (menu_type, user_id)
        )
        self.conn.commit()

    def add_food_suggestion(self, user_id, suggestion):
        user = self.get_user(user_id)
        current = user[4] if user else ''
        new_suggestions = current + f"\n{datetime.now().strftime('%d.%m %H:%M')}: {suggestion}"
        self.cursor.execute(
            'UPDATE users SET food_suggestions = ? WHERE id = ?',
            (new_suggestions.strip(), user_id)
        )
        self.conn.commit()

    def get_all_suggestions(self):
        self.cursor.execute('SELECT id, food_suggestions FROM users WHERE food_suggestions != ""')
        return self.cursor.fetchall()

    def get_all_users(self):
        self.cursor.execute('SELECT id, role FROM users')
        return self.cursor.fetchall()

    # Методы для склада
    def add_product(self, name, weight, unit):
        self.cursor.execute(
            'SELECT id, weight FROM warehouse WHERE name = ? AND unit = ?',
            (name, unit)
        )
        existing = self.cursor.fetchone()

        if existing:
            new_weight = existing[1] + weight
            self.cursor.execute(
                'UPDATE warehouse SET weight = ?, last_updated = CURRENT_TIMESTAMP WHERE id = ?',
                (new_weight, existing[0])
            )
        else:
            self.cursor.execute(
                'INSERT INTO warehouse (name, weight, unit) VALUES (?, ?, ?)',
                (name, weight, unit)
            )
        self.conn.commit()

    def get_warehouse(self):
        self.cursor.execute('SELECT name, weight, unit FROM warehouse ORDER BY name')
        return self.cursor.fetchall()

    # Методы для инфраструктуры
    def update_infrastructure(self, electricity=None, water=None):
        if electricity is not None:
            self.cursor.execute(
                'UPDATE infrastructure SET electricity = ?, last_checked = CURRENT_TIMESTAMP WHERE id = 1',
                (electricity,)
            )
        if water is not None:
            self.cursor.execute(
                'UPDATE infrastructure SET water = ?, last_checked = CURRENT_TIMESTAMP WHERE id = 1',
                (water,)
            )
        self.conn.commit()

    def get_infrastructure(self):
        self.cursor.execute('SELECT electricity, water FROM infrastructure WHERE id = 1')
        return self.cursor.fetchone()

    def close(self):
        self.conn.close()