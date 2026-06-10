import sqlite3
import os

DB_PATH = os.path.join('data', 'database.db')

def init_db():
    """Инициализация БД: создание таблиц, пользователей, тестовые данные."""
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Таблица ролей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # 2. Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role_id INTEGER NOT NULL,
            FOREIGN KEY (role_id) REFERENCES roles (id) ON DELETE CASCADE
        )
    ''')
    
    # 3. Таблица категорий
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # 4. Таблица производителей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS manufacturers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # 5. Таблица товаров
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            photo_path TEXT,
            name TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            description TEXT,
            manufacturer_id INTEGER NOT NULL,
            supplier TEXT,
            price REAL NOT NULL CHECK(price >= 0),
            unit TEXT,
            quantity INTEGER NOT NULL CHECK(quantity >= 0),
            discount INTEGER DEFAULT 0 CHECK(discount >= 0 AND discount <= 100),
            FOREIGN KEY (category_id) REFERENCES categories (id),
            FOREIGN KEY (manufacturer_id) REFERENCES manufacturers (id)
        )
    ''')
    
    # 6. Заполнение ролей (если пусто)
    cursor.executemany('INSERT OR IGNORE INTO roles (id, name) VALUES (?, ?)', 
                       [(1, 'guest'), (2, 'client'), (3, 'manager'), (4, 'admin')])
    
    # 7. Создание тестового администратора
    cursor.execute('''
        INSERT OR IGNORE INTO users (id, login, password, full_name, role_id)
        VALUES (1, 'admin', 'admin', 'Администратор Системы', 4)
    ''')
    
    # 8. Создание тестового менеджера
    cursor.execute('''
        INSERT OR IGNORE INTO users (id, login, password, full_name, role_id)
        VALUES (2, 'manager', 'manager', 'Менеджер Петров И.С.', 3)
    ''')
    
    # 9. Создание тестового клиента
    cursor.execute('''
        INSERT OR IGNORE INTO users (id, login, password, full_name, role_id)
        VALUES (3, 'client', 'client', 'Клиент Сидоров А.А.', 2)
    ''')
    
    conn.commit()
    
    # 10. Заполнение тестовыми данными, если таблицы пусты
    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] == 0:
        # Категории
        categories = ['Пиломатериалы', 'Крепеж', 'Лакокрасочные', 'Сантехника', 'Электротовары', 'Инструмент']
        for cat in categories:
            cursor.execute("INSERT INTO categories (name) VALUES (?)", (cat,))
        
        # Производители
        manufacturers = [
            'ООО "ЛесПром"', 
            'ЗАО "КрепежМастер"', 
            'ПАО "Краски Дона"', 
            'ООО "СантехМир"',
            'ООО "ЭлектроСтандарт"',
            'ЗАО "ИнструментПлюс"'
        ]
        for man in manufacturers:
            cursor.execute("INSERT INTO manufacturers (name) VALUES (?)", (man,))
        
        conn.commit()
        
        # Получаем ID для связей
        cursor.execute("SELECT id, name FROM categories")
        cat_map = {name: id for id, name in cursor.fetchall()}
        
        cursor.execute("SELECT id, name FROM manufacturers")
        man_map = {name: id for id, name in cursor.fetchall()}
        
        # Товары с разными скидками и количеством для демонстрации подсветки
        products_data = [
            ('Доска обрезная 25x150 мм', cat_map['Пиломатериалы'], 'Сухая строганная доска, сорт 1', man_map['ООО "ЛесПром"'], 'ЛесПром', 850.00, 'м³', 150, 5),
            ('Гвозди 3x70 мм оцинкованные', cat_map['Крепеж'], 'Упаковка 1 кг', man_map['ЗАО "КрепежМастер"'], 'КрепежМастер', 120.00, 'кг', 500, 0),
            ('Краска акриловая белая 2.7л', cat_map['Лакокрасочные'], 'Для внутренних работ, матовая', man_map['ПАО "Краски Дона"'], 'Краски Дона', 1450.00, 'шт', 30, 15),  # скидка >12%
            ('Смеситель для кухни шаровый', cat_map['Сантехника'], 'Поворотный излив', man_map['ООО "СантехМир"'], 'СантехМир', 2500.00, 'шт', 8, 10),
            ('Лампочка светодиодная 12W', cat_map['Электротовары'], 'Цоколь E27, 4000K', man_map['ООО "ЭлектроСтандарт"'], 'ЭлектроСтандарт', 350.00, 'шт', 0, 0),  # нет на складе
            ('Молоток слесарный 500г', cat_map['Инструмент'], 'Стеклопластиковая рукоятка', man_map['ЗАО "ИнструментПлюс"'], 'ИнструментПлюс', 890.00, 'шт', 45, 20),  # скидка >12%
            ('Шуруповерт аккумуляторный', cat_map['Инструмент'], '12V, 2 аккумулятора', man_map['ЗАО "ИнструментПлюс"'], 'ИнструментПлюс', 4500.00, 'шт', 12, 8),
            ('Водонагреватель накопительный 50л', cat_map['Сантехника'], 'Электрический', man_map['ООО "СантехМир"'], 'СантехМир', 12500.00, 'шт', 5, 15),  # скидка >12%
        ]
        
        for p in products_data:
            cursor.execute('''
                INSERT INTO products (name, category_id, description, manufacturer_id, supplier, price, unit, quantity, discount)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8]))
        
        conn.commit()
    
    conn.close()
    print("База данных успешно инициализирована. Данные загружены.")

def get_user_by_credentials(login, password):
    """Проверка логина и пароля, возвращает словарь пользователя или None."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT users.id, users.login, users.full_name, roles.name as role_name
        FROM users
        JOIN roles ON users.role_id = roles.id
        WHERE users.login = ? AND users.password = ?
    ''', (login, password))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def get_all_products(search_text="", manufacturer_id=None, sort_by="name", sort_order="ASC"):
    """Получение товаров с фильтрацией, поиском и сортировкой."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = '''
        SELECT products.*, 
               categories.name as category_name, 
               manufacturers.name as manufacturer_name
        FROM products
        JOIN categories ON products.category_id = categories.id
        JOIN manufacturers ON products.manufacturer_id = manufacturers.id
        WHERE 1=1
    '''
    params = []
    
    # Поиск по текстовым полям
    if search_text:
        query += ''' AND (
            products.name LIKE ? OR 
            products.description LIKE ? OR 
            products.supplier LIKE ? OR 
            categories.name LIKE ? OR 
            manufacturers.name LIKE ?
        )'''
        like_pattern = f'%{search_text}%'
        params.extend([like_pattern] * 5)
    
    # Фильтр по производителю
    if manufacturer_id:
        query += " AND products.manufacturer_id = ?"
        params.append(manufacturer_id)
    
    # Сортировка
    allowed_columns = {'id': 'products.id', 'name': 'products.name', 'price': 'products.price', 'quantity': 'products.quantity'}
    sort_column = allowed_columns.get(sort_by, 'products.name')
    sort_dir = 'ASC' if sort_order.upper() == 'ASC' else 'DESC'
    query += f" ORDER BY {sort_column} {sort_dir}"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_product_by_id(product_id):
    """Получение одного товара для редактирования."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT products.*, 
               categories.name as category_name, 
               manufacturers.name as manufacturer_name
        FROM products
        JOIN categories ON products.category_id = categories.id
        JOIN manufacturers ON products.manufacturer_id = manufacturers.id
        WHERE products.id = ?
    ''', (product_id,))
    product = cursor.fetchone()
    conn.close()
    return dict(product) if product else None

def add_product(product_data):
    """Добавление нового товара."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO products (photo_path, name, category_id, description, manufacturer_id, supplier, price, unit, quantity, discount)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        product_data.get('photo_path'),
        product_data['name'],
        product_data['category_id'],
        product_data['description'],
        product_data['manufacturer_id'],
        product_data['supplier'],
        product_data['price'],
        product_data['unit'],
        product_data['quantity'],
        product_data['discount']
    ))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def update_product(product_id, product_data):
    """Обновление существующего товара."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE products
        SET photo_path=?, name=?, category_id=?, description=?, manufacturer_id=?, 
            supplier=?, price=?, unit=?, quantity=?, discount=?
        WHERE id=?
    ''', (
        product_data.get('photo_path'),
        product_data['name'],
        product_data['category_id'],
        product_data['description'],
        product_data['manufacturer_id'],
        product_data['supplier'],
        product_data['price'],
        product_data['unit'],
        product_data['quantity'],
        product_data['discount'],
        product_id
    ))
    conn.commit()
    conn.close()

def delete_product(product_id):
    """Удаление товара."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()

def get_all_categories():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM categories")
    cats = cursor.fetchall()
    conn.close()
    return cats

def get_all_manufacturers():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM manufacturers")
    mans = cursor.fetchall()
    conn.close()
    return mans