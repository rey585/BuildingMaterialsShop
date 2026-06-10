import sqlite3
import pandas as pd
import os
from db_manager import DB_PATH

RESOURCES_DIR = "resources"

def import_categories_and_products():
    """Импорт товаров из Tovar.xlsx"""
    file_path = os.path.join(RESOURCES_DIR, "Tovar.xlsx")
    if not os.path.exists(file_path):
        print(f"Файл {file_path} не найден")
        return
    
    df = pd.read_excel(file_path)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Получаем существующие категории и производителей
    cursor.execute("SELECT id, name FROM categories")
    categories = {name: id for id, name in cursor.fetchall()}
    
    cursor.execute("SELECT id, name FROM manufacturers")
    manufacturers = {name: id for id, name in cursor.fetchall()}
    
    for _, row in df.iterrows():
        # Категория
        cat_name = row.get('Категория', '')
        if cat_name and cat_name not in categories:
            cursor.execute("INSERT INTO categories (name) VALUES (?)", (cat_name,))
            conn.commit()
            cat_id = cursor.lastrowid
            categories[cat_name] = cat_id
        else:
            cat_id = categories.get(cat_name)
        
        # Производитель
        man_name = row.get('Производитель', '')
        if man_name and man_name not in manufacturers:
            cursor.execute("INSERT INTO manufacturers (name) VALUES (?)", (man_name,))
            conn.commit()
            man_id = cursor.lastrowid
            manufacturers[man_name] = man_id
        else:
            man_id = manufacturers.get(man_name)
        
        # Вставка товара
        cursor.execute('''
            INSERT OR REPLACE INTO products 
            (id, name, category_id, description, manufacturer_id, supplier, price, unit, quantity, discount, photo_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            int(row.get('ID', 0)) if pd.notna(row.get('ID')) else None,
            str(row.get('Наименование', '')),
            cat_id,
            str(row.get('Описание', '')),
            man_id,
            str(row.get('Поставщик', '')),
            float(row.get('Цена', 0)),
            str(row.get('Ед_изм', '')),
            int(row.get('Количество', 0)),
            int(row.get('Скидка', 0)),
            str(row.get('Фото', ''))
        ))
    
    conn.commit()
    conn.close()
    print("Товары импортированы")

def import_users():
    """Импорт пользователей из user_import.xlsx"""
    file_path = os.path.join(RESOURCES_DIR, "user_import.xlsx")
    if not os.path.exists(file_path):
        print(f"Файл {file_path} не найден")
        return
    
    df = pd.read_excel(file_path)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Роли: 1-guest, 2-client, 3-manager, 4-admin
    role_map = {'гость': 1, 'клиент': 2, 'менеджер': 3, 'администратор': 4}
    
    for _, row in df.iterrows():
        role_name = str(row.get('Роль', 'клиент')).lower()
        role_id = role_map.get(role_name, 2)
        
        cursor.execute('''
            INSERT OR REPLACE INTO users (id, login, password, full_name, role_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            int(row.get('ID', 0)) if pd.notna(row.get('ID')) else None,
            str(row.get('Логин', '')),
            str(row.get('Пароль', '')),
            str(row.get('ФИО', '')),
            role_id
        ))
    
    conn.commit()
    conn.close()
    print("Пользователи импортированы")

def import_orders_and_pickup_points():
    """Импорт заказов и пунктов выдачи"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Создаём таблицы для заказов, если их нет
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pickup_points (
            id INTEGER PRIMARY KEY,
            address TEXT,
            city TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            order_number TEXT,
            order_date TEXT,
            user_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            pickup_point_id INTEGER,
            status TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id)
        )
    ''')
    
    # Импорт пунктов выдачи
    pp_file = os.path.join(RESOURCES_DIR, "Пункты выдачи_import.xlsx")
    if os.path.exists(pp_file):
        df_pp = pd.read_excel(pp_file)
        for _, row in df_pp.iterrows():
            cursor.execute('''
                INSERT OR REPLACE INTO pickup_points (id, address, city)
                VALUES (?, ?, ?)
            ''', (
                int(row.get('ID', 0)) if pd.notna(row.get('ID')) else None,
                str(row.get('Адрес', '')),
                str(row.get('Город', ''))
            ))
        print("Пункты выдачи импортированы")
    
    # Импорт заказов
    orders_file = os.path.join(RESOURCES_DIR, "3aka3_import.xlsx")
    if os.path.exists(orders_file):
        df_orders = pd.read_excel(orders_file)
        for _, row in df_orders.iterrows():
            cursor.execute('''
                INSERT OR REPLACE INTO orders (id, order_number, order_date, user_id, product_id, quantity, pickup_point_id, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                int(row.get('ID', 0)) if pd.notna(row.get('ID')) else None,
                str(row.get('Номер заказа', '')),
                str(row.get('Дата', '')),
                int(row.get('ID пользователя', 0)) if pd.notna(row.get('ID пользователя')) else None,
                int(row.get('ID товара', 0)) if pd.notna(row.get('ID товара')) else None,
                int(row.get('Количество', 0)),
                int(row.get('ID пункта выдачи', 0)) if pd.notna(row.get('ID пункта выдачи')) else None,
                str(row.get('Статус', 'новый'))
            ))
        print("Заказы импортированы")
    
    conn.commit()
    conn.close()

def import_all():
    """Запуск всех импортов"""
    print("Начинаю импорт данных...")
    import_categories_and_products()
    import_users()
    import_orders_and_pickup_points()
    print("Импорт завершён!")

if __name__ == "__main__":
    import_all()