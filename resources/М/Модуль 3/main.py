import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import shutil
from db_manager import *

# --- Конфигурация ---
RESOURCES_DIR = "resources"
IMAGES_DIR = os.path.join("data", "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

# Цвета по руководству стиля
COLOR_MAIN_BG = "#FFFFFF"
COLOR_ACCENT = "#DAA520"
COLOR_HIGHLIGHT = "#B8860B"
COLOR_DISCOUNT_BG = "#F4A460"
COLOR_OUT_OF_STOCK = "#ADD8E6"  # Голубой

def get_default_photo():
    """Возвращает путь к картинке-заглушке."""
    default = os.path.join(RESOURCES_DIR, "picture.png")
    if os.path.exists(default):
        return default
    return None

class LoginWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Авторизация - СтройМатериалы")
        self.window.geometry("400x300")
        self.window.configure(bg=COLOR_MAIN_BG)
        
        # Установка иконки (если есть)
        icon_path = os.path.join(RESOURCES_DIR, "icon.ico")
        if os.path.exists(icon_path):
            self.window.iconbitmap(icon_path)
        
        # Логотип (текстовый вместо изображения, т.к. нет PIL)
        logo_frame = tk.Frame(self.window, bg=COLOR_ACCENT, height=80)
        logo_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Label(logo_frame, text="СТРОЙМАТЕРИАЛЫ", font=("Calibri", 20, "bold"), 
                 bg=COLOR_ACCENT, fg="white").pack(pady=20)
        
        tk.Label(self.window, text="Вход в систему", font=("Calibri", 16, "bold"), 
                 bg=COLOR_MAIN_BG).pack(pady=5)
        
        frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        frame.pack(pady=20)
        
        tk.Label(frame, text="Логин:", bg=COLOR_MAIN_BG, font=("Calibri", 11)).grid(row=0, column=0, padx=5, pady=5)
        self.entry_login = tk.Entry(frame, font=("Calibri", 11))
        self.entry_login.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Пароль:", bg=COLOR_MAIN_BG, font=("Calibri", 11)).grid(row=1, column=0, padx=5, pady=5)
        self.entry_pass = tk.Entry(frame, show="*", font=("Calibri", 11))
        self.entry_pass.grid(row=1, column=1, padx=5, pady=5)
        
        btn_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Войти", command=self.login, bg=COLOR_ACCENT, 
                  fg="white", width=12, font=("Calibri", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Войти как гость", command=self.guest_login, 
                  bg=COLOR_HIGHLIGHT, fg="white", width=15, font=("Calibri", 10)).pack(side=tk.LEFT, padx=5)
        
        self.window.mainloop()
    
    def login(self):
        login = self.entry_login.get()
        password = self.entry_pass.get()
        user = get_user_by_credentials(login, password)
        if user:
            self.window.destroy()
            MainApp(user)
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")
    
    def guest_login(self):
        self.window.destroy()
        guest_user = {'id': 0, 'login': 'guest', 'full_name': 'Гость', 'role_name': 'guest'}
        MainApp(guest_user)

class MainApp:
    def __init__(self, user):
        self.user = user
        self.current_sort = "name"
        self.current_order = "ASC"
        self.current_search = ""
        self.current_manufacturer = None
        
        self.window = tk.Tk()
        self.window.title(f"СтройМатериалы - {user['full_name']}")
        self.window.geometry("1200x700")
        self.window.configure(bg=COLOR_MAIN_BG)
        
        icon_path = os.path.join(RESOURCES_DIR, "icon.ico")
        if os.path.exists(icon_path):
            self.window.iconbitmap(icon_path)
        
        # Верхняя панель
        top_frame = tk.Frame(self.window, bg=COLOR_ACCENT, height=50)
        top_frame.pack(fill=tk.X)
        
        tk.Label(top_frame, text=f"Пользователь: {user['full_name']}", bg=COLOR_ACCENT, 
                 fg="white", font=("Calibri", 10)).pack(side=tk.RIGHT, padx=10, pady=5)
        tk.Button(top_frame, text="Выйти", command=self.logout, bg=COLOR_HIGHLIGHT, 
                  fg="white", font=("Calibri", 9)).pack(side=tk.RIGHT, padx=5, pady=5)
        
        # Основная рамка
        main_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Панель фильтров (только для менеджера и админа)
        if user['role_name'] in ['manager', 'admin']:
            filter_frame = tk.Frame(main_frame, bg=COLOR_MAIN_BG)
            filter_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(filter_frame, text="Поиск:", bg=COLOR_MAIN_BG, font=("Calibri", 10)).pack(side=tk.LEFT, padx=5)
            self.search_entry = tk.Entry(filter_frame, width=30, font=("Calibri", 10))
            self.search_entry.pack(side=tk.LEFT, padx=5)
            self.search_entry.bind('<KeyRelease>', lambda e: self.apply_filters())
            
            tk.Label(filter_frame, text="Производитель:", bg=COLOR_MAIN_BG, font=("Calibri", 10)).pack(side=tk.LEFT, padx=5)
            self.manufacturer_var = tk.StringVar(value="Все производители")
            self.man_combo = ttk.Combobox(filter_frame, textvariable=self.manufacturer_var, width=20)
            self.man_combo.pack(side=tk.LEFT, padx=5)
            self.man_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())
            self.update_manufacturers_list()
        
        # Кнопка добавления (только для админа)
        if user['role_name'] == 'admin':
            tk.Button(main_frame, text="Добавить товар", command=self.add_product, 
                      bg=COLOR_ACCENT, fg="white", font=("Calibri", 10)).pack(pady=5)
        
        # Таблица товаров
        columns = ("id", "name", "category", "description", "manufacturer", "price_info", "quantity", "discount")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=20)
        
        self.tree.heading("id", text="ID", command=lambda: self.sort("id"))
        self.tree.heading("name", text="Название", command=lambda: self.sort("name"))
        self.tree.heading("category", text="Категория")
        self.tree.heading("description", text="Описание")
        self.tree.heading("manufacturer", text="Производитель")
        self.tree.heading("price_info", text="Цена", command=lambda: self.sort("price"))
        self.tree.heading("quantity", text="Кол-во", command=lambda: self.sort("quantity"))
        self.tree.heading("discount", text="Скидка %")
        
        self.tree.column("id", width=50)
        self.tree.column("name", width=200)
        self.tree.column("category", width=100)
        self.tree.column("description", width=250)
        self.tree.column("manufacturer", width=150)
        self.tree.column("price_info", width=120)
        self.tree.column("quantity", width=80)
        self.tree.column("discount", width=80)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Двойной клик для редактирования (админ)
        if user['role_name'] == 'admin':
            self.tree.bind("<Double-1>", self.edit_product)
        
        self.refresh_products()
        self.window.mainloop()
    
    def update_manufacturers_list(self):
        mans = get_all_manufacturers()
        items = ["Все производители"] + [m[1] for m in mans]
        self.man_combo['values'] = items
        self.manufacturer_var.set("Все производители")
    
    def apply_filters(self):
        self.current_search = self.search_entry.get().strip()
        selected_man = self.manufacturer_var.get()
        if selected_man == "Все производители":
            self.current_manufacturer = None
        else:
            mans = get_all_manufacturers()
            for m_id, m_name in mans:
                if m_name == selected_man:
                    self.current_manufacturer = m_id
                    break
        self.refresh_products()
    
    def sort(self, column):
        if self.current_sort == column:
            self.current_order = "DESC" if self.current_order == "ASC" else "ASC"
        else:
            self.current_sort = column
            self.current_order = "ASC"
        self.refresh_products()
    
    def refresh_products(self):
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        products = get_all_products(
            search_text=self.current_search if self.user['role_name'] in ['manager','admin'] else "",
            manufacturer_id=self.current_manufacturer if self.user['role_name'] in ['manager','admin'] else None,
            sort_by=self.current_sort,
            sort_order=self.current_order
        )
        
        for prod in products:
            # Формируем цену со скидкой
            price = prod['price']
            discount = prod['discount']
            final_price = price * (100 - discount) / 100
            
            if discount > 0:
                price_text = f"{price:.2f} → {final_price:.2f} руб."
            else:
                price_text = f"{price:.2f} руб."
            
            # Вставка строки
            item_id = self.tree.insert("", tk.END, values=(
                prod['id'],
                prod['name'],
                prod['category_name'],
                (prod['description'][:80] + '...') if prod['description'] and len(prod['description']) > 80 else (prod['description'] or ''),
                prod['manufacturer_name'],
                price_text,
                prod['quantity'],
                f"{discount}%"
            ))
            
            # Подсветка строки
            tags = []
            if prod['quantity'] == 0:
                tags.append('out_of_stock')
            elif discount > 12:
                tags.append('high_discount')
            
            if tags:
                self.tree.item(item_id, tags=tags)
        
        # Настройка тегов
        self.tree.tag_configure('out_of_stock', background=COLOR_OUT_OF_STOCK)
        self.tree.tag_configure('high_discount', background=COLOR_DISCOUNT_BG)
    
    def add_product(self):
        ProductEditor(self, None)
    
    def edit_product(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        product_id = int(item['values'][0])
        ProductEditor(self, product_id)
    
    def logout(self):
        self.window.destroy()
        LoginWindow()

class ProductEditor:
    def __init__(self, parent_app, product_id=None):
        self.parent = parent_app
        self.product_id = product_id
        self.window = tk.Toplevel(parent_app.window)
        self.window.title("Добавление товара" if product_id is None else "Редактирование товара")
        self.window.geometry("500x600")
        self.window.configure(bg=COLOR_MAIN_BG)
        self.window.grab_set()
        
        # Заполнение данными
        self.product_data = None
        if product_id:
            self.product_data = get_product_by_id(product_id)
        
        # Поля ввода (без фото, т.к. нет PIL)
        row = 0
        
        tk.Label(self.window, text="Название:*", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.name_entry = tk.Entry(self.window, width=40, font=("Calibri", 10))
        self.name_entry.grid(row=row, column=1, columnspan=2, sticky="w")
        row += 1
        
        tk.Label(self.window, text="Категория:*", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.category_combo = ttk.Combobox(self.window, width=37)
        self.category_combo.grid(row=row, column=1, columnspan=2, sticky="w")
        cats = get_all_categories()
        self.category_combo['values'] = [c[1] for c in cats]
        row += 1
        
        tk.Label(self.window, text="Описание:", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="ne", padx=5, pady=5)
        self.desc_text = tk.Text(self.window, width=40, height=5, font=("Calibri", 10))
        self.desc_text.grid(row=row, column=1, columnspan=2, sticky="w")
        row += 1
        
        tk.Label(self.window, text="Производитель:*", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.man_combo = ttk.Combobox(self.window, width=37)
        self.man_combo.grid(row=row, column=1, columnspan=2, sticky="w")
        mans = get_all_manufacturers()
        self.man_combo['values'] = [m[1] for m in mans]
        row += 1
        
        tk.Label(self.window, text="Поставщик:", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.supplier_entry = tk.Entry(self.window, width=40, font=("Calibri", 10))
        self.supplier_entry.grid(row=row, column=1, columnspan=2, sticky="w")
        row += 1
        
        tk.Label(self.window, text="Цена:*", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.price_entry = tk.Entry(self.window, width=20, font=("Calibri", 10))
        self.price_entry.grid(row=row, column=1, sticky="w")
        row += 1
        
        tk.Label(self.window, text="Ед. изм.:", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.unit_entry = tk.Entry(self.window, width=20, font=("Calibri", 10))
        self.unit_entry.grid(row=row, column=1, sticky="w")
        row += 1
        
        tk.Label(self.window, text="Кол-во на складе:*", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.quantity_entry = tk.Entry(self.window, width=20, font=("Calibri", 10))
        self.quantity_entry.grid(row=row, column=1, sticky="w")
        row += 1
        
        tk.Label(self.window, text="Скидка (%):", bg=COLOR_MAIN_BG, font=("Calibri", 10)).grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.discount_entry = tk.Entry(self.window, width=20, font=("Calibri", 10))
        self.discount_entry.grid(row=row, column=1, sticky="w")
        row += 1
        
        if self.product_data:
            self.name_entry.insert(0, self.product_data['name'])
            for i, (cid, cname) in enumerate(cats):
                if cname == self.product_data['category_name']:
                    self.category_combo.current(i)
                    break
            self.desc_text.insert("1.0", self.product_data.get('description', ''))
            for i, (mid, mname) in enumerate(mans):
                if mname == self.product_data['manufacturer_name']:
                    self.man_combo.current(i)
                    break
            self.supplier_entry.insert(0, self.product_data.get('supplier', ''))
            self.price_entry.insert(0, str(self.product_data['price']))
            self.unit_entry.insert(0, self.product_data.get('unit', ''))
            self.quantity_entry.insert(0, str(self.product_data['quantity']))
            self.discount_entry.insert(0, str(self.product_data['discount']))
        
        # Кнопки
        btn_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        btn_frame.grid(row=row, column=0, columnspan=3, pady=20)
        tk.Button(btn_frame, text="Сохранить", command=self.save_product, 
                  bg=COLOR_ACCENT, fg="white", width=15).pack(side=tk.LEFT, padx=5)
        if product_id:
            tk.Button(btn_frame, text="Удалить", command=self.delete_product, 
                      bg="red", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Отмена", command=self.window.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def save_product(self):
        # Валидация
        try:
            name = self.name_entry.get().strip()
            if not name:
                raise ValueError("Название товара обязательно")
            price = float(self.price_entry.get())
            if price < 0:
                raise ValueError("Цена не может быть отрицательной")
            quantity = int(self.quantity_entry.get())
            if quantity < 0:
                raise ValueError("Количество не может быть отрицательным")
            discount = int(self.discount_entry.get() or 0)
            if discount < 0 or discount > 100:
                raise ValueError("Скидка от 0 до 100%")
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return
        
        cat_name = self.category_combo.get()
        man_name = self.man_combo.get()
        cat_id = None
        man_id = None
        for cid, cname in get_all_categories():
            if cname == cat_name:
                cat_id = cid
                break
        for mid, mname in get_all_manufacturers():
            if mname == man_name:
                man_id = mid
                break
        
        if cat_id is None or man_id is None:
            messagebox.showerror("Ошибка", "Выберите категорию и производителя")
            return
        
        data = {
            'photo_path': None,
            'name': name,
            'category_id': cat_id,
            'description': self.desc_text.get("1.0", tk.END).strip(),
            'manufacturer_id': man_id,
            'supplier': self.supplier_entry.get(),
            'price': price,
            'unit': self.unit_entry.get(),
            'quantity': quantity,
            'discount': discount
        }
        
        if self.product_id:
            update_product(self.product_id, data)
            messagebox.showinfo("Успех", "Товар обновлён")
        else:
            new_id = add_product(data)
            messagebox.showinfo("Успех", f"Товар добавлен с ID {new_id}")
        
        self.parent.refresh_products()
        self.window.destroy()
    
    def delete_product(self):
        if messagebox.askyesno("Подтверждение", "Удалить товар навсегда?"):
            try:
                delete_product(self.product_id)
                messagebox.showinfo("Успех", "Товар удалён")
                self.parent.refresh_products()
                self.window.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить: {e}")

if __name__ == "__main__":
    init_db()
    LoginWindow()