import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import re  # для проверки email

COLORS = {
    "primary": "#6A4C93",          # Фиолетовый основной
    "primary_light": "#8B6FB1",    # Светлый фиолетовый
    "secondary": "#F4A261",        # Бежевый/оранжевый акцент
    "accent": "#E76F51",           # Коралловый акцент
    "light": "#FFF8F0",            # Светлый бежевый фон
    "white": "#FFFFFF",            # Белый
    "gray": "#EDE7DC",            # Серо-бежевый
    "dark_gray": "#8B817C",        # Темно-серый
    "dark": "#4A4453",            # Темно-фиолетовый
    "success": "#2A9D8F",         # Бирюзовый успех
    "warning": "#E9C46A",         # Золотой предупреждение
    "danger": "#E63946",          # Красный опасность
    "sidebar": "#5A4A78"          # Боковая панель фиолетовая
}

FONTS = {
    "title": ("Arial", 24, "bold"),
    "h1": ("Arial", 18, "bold"),
    "h2": ("Arial", 16, "bold"),
    "body": ("Arial", 12),
    "small": ("Arial", 10)
}

# Курс доллара к рублю
USD_TO_RUB = 90.0

def usd_to_rub(usd_amount):
    """Конвертирует доллары в рубли"""
    return usd_amount * USD_TO_RUB

def format_rubles(amount):
    """Форматирует сумму в рубли"""
    return f"{amount:,.2f} ₽".replace(',', ' ')

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("familia.db", check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.init_db()
    
    def init_db(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT,
                is_admin INTEGER DEFAULT 0
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                category TEXT,
                image TEXT,
                stock INTEGER DEFAULT 10,
                rating REAL DEFAULT 4.5,
                discount INTEGER DEFAULT 0
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                user_id INTEGER,
                product_id INTEGER,
                PRIMARY KEY (user_id, product_id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cart (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_id INTEGER,
                quantity INTEGER DEFAULT 1,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, product_id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                total REAL,
                status TEXT DEFAULT 'pending',
                address TEXT,
                phone TEXT,
                payment_method TEXT,
                date TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                order_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                price REAL,
                FOREIGN KEY (order_id) REFERENCES orders(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        ''')
        
        self.add_sample_data()
        self.conn.commit()
    
    def add_sample_data(self):
        self.cursor.execute("SELECT COUNT(*) FROM products")
        if self.cursor.fetchone()[0] == 0:
            products = [
                # Телефоны
                ("iPhone 14 Pro", "Смартфон Apple", 999.99, "Телефоны", "📱", 20, 4.8, 10),
                ("Samsung Galaxy S23", "Смартфон Samsung", 799.99, "Телефоны", "📱", 15, 4.7, 5),
                ("Xiaomi Redmi Note 12", "Смартфон Xiaomi", 299.99, "Телефоны", "📱", 30, 4.6, 15),
                ("Google Pixel 7", "Смартфон Google", 699.99, "Телефоны", "📱", 12, 4.8, 0),
                
                # Ноутбуки
                ("MacBook Air M2", "Ноутбук Apple", 1299.99, "Ноутбуки", "💻", 15, 4.9, 5),
                ("Lenovo ThinkPad X1", "Бизнес-ноутбук", 1199.99, "Ноутбуки", "💻", 10, 4.8, 10),
                ("ASUS ROG Strix", "Игровой ноутбук", 1499.99, "Ноутбуки", "💻", 8, 4.9, 0),
                ("Dell XPS 13", "Ультрабук", 1099.99, "Ноутбуки", "💻", 12, 4.7, 8),
                
                # Телевизоры
                ("Samsung TV 4K", "Телевизор 55 дюймов", 799.99, "Телевизоры", "📺", 8, 4.7, 15),
                ("LG OLED 65", "Телевизор OLED 65''", 1299.99, "Телевизоры", "📺", 6, 4.9, 10),
                ("Sony Bravia 4K", "Телевизор Sony 50''", 899.99, "Телевизоры", "📺", 10, 4.6, 20),
                
                # Консоли
                ("Sony PlayStation 5", "Игровая консоль", 499.99, "Консоли", "🎮", 5, 4.9, 0),
                ("Xbox Series X", "Игровая консоль", 499.99, "Консоли", "🎮", 7, 4.8, 5),
                ("Nintendo Switch OLED", "Гибридная консоль", 349.99, "Консоли", "🎮", 15, 4.7, 0),
                
                # Обувь
                ("Nike Air Max", "Кроссовки спортивные", 129.99, "Обувь", "👟", 50, 4.6, 20),
                ("Adidas Ultraboost", "Беговые кроссовки", 149.99, "Обувь", "👟", 35, 4.8, 15),
                ("Reebok Classic", "Кроссовки классические", 89.99, "Обувь", "👟", 40, 4.5, 10),
                ("Timberland Boots", "Ботинки Timberland", 199.99, "Обувь", "👢", 20, 4.7, 25),
                
                # ОДЕЖДА - ДОБАВЛЕНО МНОГО ТОВАРОВ
                ("Levi's Джинсы", "Джинсы классические", 89.99, "Одежда", "👖", 30, 4.5, 10),
                ("Hoodie Nike", "Толстовка с капюшоном", 69.99, "Одежда", "🧥", 25, 4.6, 15),
                ("Футболка Polo", "Хлопковая футболка", 29.99, "Одежда", "👕", 60, 4.4, 5),
                ("Курта The North Face", "Ветровка", 149.99, "Одежда", "🧥", 15, 4.8, 20),
                ("Рубашка Oxford", "Классическая рубашка", 49.99, "Одежда", "👔", 40, 4.5, 10),
                ("Шорты Adidas", "Спортивные шорты", 34.99, "Одежда", "🩳", 50, 4.3, 0),
                ("Пальто Wool", "Теплое зимнее пальто", 199.99, "Одежда", "🧥", 12, 4.9, 30),
                ("Юбка Midi", "Юбка миди длины", 39.99, "Одежда", "👗", 35, 4.6, 15),
                ("Платье Cocktail", "Коктельное платье", 79.99, "Одежда", "👗", 20, 4.7, 25),
                ("Свитер Cashmere", "Кашемировый свитер", 129.99, "Одежда", "🧶", 18, 4.8, 20),
                ("Блейзер Classic", "Классический блейзер", 89.99, "Одежда", "👔", 22, 4.5, 10),
                ("Шарф Wool", "Шерстяной шарф", 24.99, "Одежда", "🧣", 45, 4.4, 0),
                ("Перчатки Leather", "Кожаные перчатки", 39.99, "Одежда", "🧤", 30, 4.6, 5),
                ("Костюм спортивный", "Спортивный костюм Adidas", 79.99, "Одежда", "👕", 25, 4.7, 15),
                ("Купальник Beach", "Пляжный купальник", 44.99, "Одежда", "👙", 40, 4.5, 10),
                ("Халат Bath", "Махровый халат", 59.99, "Одежда", "🛀", 20, 4.6, 20),
                ("Носки Cotton", "Хлопковые носки 5 пар", 14.99, "Одежда", "🧦", 100, 4.3, 0),
                ("Белье Silk", "Шелковое белье", 49.99, "Одежда", "👙", 30, 4.7, 15),
                ("Жилет Puffer", "Пуховый жилет", 119.99, "Одежда", "🧥", 15, 4.8, 25),
                ("Кардиган Knitted", "Вязаный кардиган", 69.99, "Одежда", "🧶", 28, 4.6, 10),
                
                # Техника
                ("Кофемашина", "Автоматическая кофемашина", 299.99, "Техника", "☕", 12, 4.8, 25),
                ("Пылесос Dyson", "Беспроводной пылесос", 399.99, "Техника", "🧹", 8, 4.9, 15),
                ("Микроволновка", "Микроволновая печь", 89.99, "Техника", "🍽️", 25, 4.5, 10),
                
                # Книги
                ("Книга Python", "Учебник программирования", 39.99, "Книги", "📚", 100, 4.9, 5),
                ("Книга по бизнесу", "Бизнес-литература", 29.99, "Книги", "📚", 80, 4.7, 0),
                ("Детская книга", "Сказки для детей", 19.99, "Книги", "📚", 150, 4.8, 20),
                
                # Гаджеты
                ("Apple Watch", "Умные часы", 399.99, "Гаджеты", "⌚", 25, 4.7, 15),
                ("iPad Air", "Планшет Apple", 599.99, "Гаджеты", "📱", 18, 4.8, 10),
                ("GoPro Hero", "Экшн-камера", 349.99, "Гаджеты", "📷", 10, 4.6, 0),
                
                # Аудио
                ("Наушники Sony", "Беспроводные наушники", 199.99, "Аудио", "🎧", 40, 4.6, 10),
                ("Колонка JBL", "Портативная колонка", 129.99, "Аудио", "🔊", 30, 4.7, 15),
                ("Наушники AirPods", "Наушники Apple", 249.99, "Аудио", "🎧", 25, 4.8, 5),
            ]
            
            for product in products:
                self.cursor.execute('''
                    INSERT INTO products (name, description, price, category, image, stock, rating, discount)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', product)
            
            # Добавляем тестовых пользователей
            self.cursor.execute('''
                INSERT OR IGNORE INTO users (email, password, full_name, is_admin)
                VALUES (?, ?, ?, ?)
            ''', ("admin@familia.ru", "admin123", "Администратор", 1))
            
            self.cursor.execute('''
                INSERT OR IGNORE INTO users (email, password, full_name, is_admin)
                VALUES (?, ?, ?, ?)
            ''', ("user@familia.ru", "user123", "Олеся", 0))
            
            self.conn.commit()
    
    # ========== ПОЛЬЗОВАТЕЛИ ==========
    def register_user(self, email, password, full_name):
        """Регистрация нового пользователя"""
        try:
            # Проверяем, существует ли пользователь
            self.cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            if self.cursor.fetchone():
                return False, "Пользователь с таким email уже существует"
            
            # Добавляем нового пользователя
            self.cursor.execute('''
                INSERT INTO users (email, password, full_name, is_admin)
                VALUES (?, ?, ?, 0)
            ''', (email, password, full_name))
            
            self.conn.commit()
            return True, "Регистрация успешна!"
        except Exception as e:
            return False, f"Ошибка регистрации: {str(e)}"
    
    def login_user(self, email, password):
        """Авторизация пользователя"""
        self.cursor.execute('''
            SELECT * FROM users WHERE email = ? AND password = ?
        ''', (email, password))
        return self.cursor.fetchone()
    
    def update_user_profile(self, user_id, email, full_name):
        """Обновление профиля пользователя"""
        try:
            self.cursor.execute('''
                UPDATE users SET email = ?, full_name = ? WHERE id = ?
            ''', (email, full_name, user_id))
            self.conn.commit()
            return True
        except:
            return False
    
    # ========== КОРЗИНА ==========
    def add_to_cart(self, user_id, product_id, quantity=1):
        try:
            self.cursor.execute('''
                INSERT INTO cart (user_id, product_id, quantity) 
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, product_id) 
                DO UPDATE SET quantity = quantity + ?
            ''', (user_id, product_id, quantity, quantity))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Ошибка добавления в корзину: {e}")
            return False
    
    def get_cart(self, user_id):
        self.cursor.execute('''
            SELECT c.id, c.product_id, c.quantity, p.name, p.price, p.discount, p.image, p.stock
            FROM cart c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
            ORDER BY c.added_at DESC
        ''', (user_id,))
        return self.cursor.fetchall()
    
    def update_cart_item(self, cart_id, quantity):
        if quantity <= 0:
            self.cursor.execute("DELETE FROM cart WHERE id = ?", (cart_id,))
        else:
            self.cursor.execute("UPDATE cart SET quantity = ? WHERE id = ?", (quantity, cart_id))
        self.conn.commit()
    
    def remove_from_cart(self, cart_id):
        self.cursor.execute("DELETE FROM cart WHERE id = ?", (cart_id,))
        self.conn.commit()
    
    def clear_cart(self, user_id):
        self.cursor.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        self.conn.commit()
    
    def get_cart_total(self, user_id):
        self.cursor.execute('''
            SELECT SUM(c.quantity * p.price * (1 - p.discount/100.0))
            FROM cart c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
        ''', (user_id,))
        result = self.cursor.fetchone()[0]
        return result if result else 0
    
    def get_cart_count(self, user_id):
        self.cursor.execute('''
            SELECT SUM(quantity) FROM cart WHERE user_id = ?
        ''', (user_id,))
        result = self.cursor.fetchone()[0]
        return result if result else 0
    
    def is_in_cart(self, user_id, product_id):
        self.cursor.execute('''
            SELECT 1 FROM cart WHERE user_id = ? AND product_id = ?
        ''', (user_id, product_id))
        return self.cursor.fetchone() is not None
    
    # ========== ЗАКАЗЫ ==========
    def create_order(self, user_id, address, phone, payment_method):
        cart_items = self.get_cart(user_id)
        if not cart_items:
            return None
        
        total = self.get_cart_total(user_id)
        
        self.cursor.execute('''
            INSERT INTO orders (user_id, total, status, address, phone, payment_method, date)
            VALUES (?, ?, ?, ?, ?, ?, date('now'))
        ''', (user_id, total, 'pending', address, phone, payment_method))
        
        order_id = self.cursor.lastrowid
        
        for item in cart_items:
            product_id = item[1]
            quantity = item[2]
            price = item[4] * (1 - item[5]/100.0)
            
            self.cursor.execute('''
                INSERT INTO order_items (order_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
            ''', (order_id, product_id, quantity, price))
            
            self.cursor.execute('''
                UPDATE products SET stock = stock - ? WHERE id = ?
            ''', (quantity, product_id))
        
        self.clear_cart(user_id)
        
        self.conn.commit()
        return order_id
    
    # ========== ОСТАЛЬНЫЕ МЕТОДЫ ==========
    def get_products(self, category=None, search=None):
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        
        if category and category != "Все категории":
            query += " AND category = ?"
            params.append(category)
        
        if search:
            query += " AND (name LIKE ? OR description LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])
        
        query += " ORDER BY rating DESC"
        self.cursor.execute(query, params)
        return self.cursor.fetchall()
    
    def get_product(self, product_id):
        self.cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        return self.cursor.fetchone()
    
    def add_to_favorites(self, user_id, product_id):
        try:
            self.cursor.execute('''
                INSERT INTO favorites (user_id, product_id) VALUES (?, ?)
            ''', (user_id, product_id))
            self.conn.commit()
            return True
        except:
            return False
    
    def remove_from_favorites(self, user_id, product_id):
        self.cursor.execute('''
            DELETE FROM favorites WHERE user_id = ? AND product_id = ?
        ''', (user_id, product_id))
        self.conn.commit()
    
    def get_favorites(self, user_id):
        self.cursor.execute('''
            SELECT p.* FROM products p
            JOIN favorites f ON p.id = f.product_id
            WHERE f.user_id = ?
        ''', (user_id,))
        return self.cursor.fetchall()
    
    def is_favorite(self, user_id, product_id):
        self.cursor.execute('''
            SELECT 1 FROM favorites WHERE user_id = ? AND product_id = ?
        ''', (user_id, product_id))
        return self.cursor.fetchone() is not None
    
    def get_orders(self, user_id):
        self.cursor.execute('''
            SELECT o.*, 
                   (SELECT COUNT(*) FROM order_items WHERE order_id = o.id) as items_count
            FROM orders o
            WHERE o.user_id = ?
            ORDER BY o.date DESC
        ''', (user_id,))
        return self.cursor.fetchall()
    
    def get_order_items(self, order_id):
        self.cursor.execute('''
            SELECT oi.*, p.name, p.image 
            FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = ?
        ''', (order_id,))
        return self.cursor.fetchall()
    
    def get_all_orders(self):
        self.cursor.execute('''
            SELECT o.*, u.email, 
                   (SELECT COUNT(*) FROM order_items WHERE order_id = o.id) as items_count
            FROM orders o
            JOIN users u ON o.user_id = u.id
            ORDER BY o.date DESC
        ''')
        return self.cursor.fetchall()
    
    def get_all_products(self):
        self.cursor.execute("SELECT * FROM products ORDER BY id")
        return self.cursor.fetchall()
    
    def get_all_users(self):
        self.cursor.execute("SELECT * FROM users ORDER BY id")
        return self.cursor.fetchall()
    
    def update_order_status(self, order_id, status):
        self.cursor.execute('''
            UPDATE orders SET status = ? WHERE id = ?
        ''', (status, order_id))
        self.conn.commit()
    
    def update_product(self, product_id, name, description, price, category, stock, discount):
        self.cursor.execute('''
            UPDATE products SET name=?, description=?, price=?, category=?, stock=?, discount=?
            WHERE id=?
        ''', (name, description, price, category, stock, discount, product_id))
        self.conn.commit()
    
    def add_product(self, name, description, price, category, stock, discount):
        self.cursor.execute('''
            INSERT INTO products (name, description, price, category, image, stock, rating, discount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, description, price, category, "📦", stock, 4.5, discount))
        self.conn.commit()
    
    def delete_product(self, product_id):
        self.cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.cursor.execute("DELETE FROM favorites WHERE product_id = ?", (product_id,))
        self.cursor.execute("DELETE FROM cart WHERE product_id = ?", (product_id,))
        self.conn.commit()
    
    def close(self):
        self.conn.close()

class ProductCard(tk.Frame):
    def __init__(self, parent, product, user_id=None, db=None, on_cart_change=None, on_favorite_change=None):
        super().__init__(parent, bg=COLORS["white"], highlightbackground=COLORS["gray"], 
                         highlightthickness=1, highlightcolor=COLORS["gray"])
        
        self.product = product
        self.user_id = user_id
        self.db = db
        self.on_cart_change = on_cart_change
        self.on_favorite_change = on_favorite_change
        
        self.is_favorite = False
        if user_id and db:
            self.is_favorite = db.is_favorite(user_id, product[0])
        
        self.create_widgets()
    
    def create_widgets(self):
        icon_label = tk.Label(self, text=self.product[5], font=("Arial", 40), 
                             bg=COLORS["white"], fg=COLORS["primary"])
        icon_label.pack(pady=(15, 5))
        
        name_label = tk.Label(self, text=self.product[1], font=FONTS["h2"], 
                             bg=COLORS["white"], fg=COLORS["dark"], wraplength=200)
        name_label.pack(pady=5)
        
        desc_label = tk.Label(self, text=self.product[2], font=FONTS["small"], 
                             bg=COLORS["white"], fg=COLORS["dark_gray"], wraplength=200)
        desc_label.pack()
        
        price_frame = tk.Frame(self, bg=COLORS["white"])
        price_frame.pack(pady=10)
        
        # КОНВЕРТАЦИЯ В РУБЛИ
        price_usd = self.product[3]
        price_rub = usd_to_rub(price_usd)
        
        if self.product[8] > 0:
            # Старая цена
            old_price_rub = usd_to_rub(price_usd)
            old_price = tk.Label(price_frame, text=format_rubles(old_price_rub), 
                                font=FONTS["small"], bg=COLORS["white"], 
                                fg=COLORS["dark_gray"], justify="left")
            old_price.pack(side="left")
            
            # Скидка
            discount_label = tk.Label(price_frame, text=f"-{self.product[8]}%", 
                                     font=FONTS["small"], bg=COLORS["secondary"], 
                                     fg="white", padx=5)
            discount_label.pack(side="left", padx=5)
            
            # Новая цена со скидкой
            new_price_usd = price_usd * (1 - self.product[8]/100)
            new_price_rub = usd_to_rub(new_price_usd)
            price_label = tk.Label(price_frame, text=format_rubles(new_price_rub), 
                                  font=FONTS["h1"], bg=COLORS["white"], 
                                  fg=COLORS["success"])
            price_label.pack(side="left", padx=5)
        else:
            # Цена без скидки
            price_label = tk.Label(price_frame, text=format_rubles(price_rub), 
                                  font=FONTS["h1"], bg=COLORS["white"], 
                                  fg=COLORS["primary"])
            price_label.pack()
        
        rating_frame = tk.Frame(self, bg=COLORS["white"])
        rating_frame.pack(pady=5)
        
        for i in range(5):
            star = "★" if i < int(self.product[7]) else "☆"
            color = COLORS["warning"] if i < int(self.product[7]) else COLORS["gray"]
            tk.Label(rating_frame, text=star, font=FONTS["body"], 
                    bg=COLORS["white"], fg=color).pack(side="left")
        
        btn_frame = tk.Frame(self, bg=COLORS["white"])
        btn_frame.pack(pady=15)
        
        # Кнопка избранного
        fav_color = COLORS["secondary"] if self.is_favorite else COLORS["gray"]
        self.fav_btn = tk.Button(btn_frame, text="❤️" if self.is_favorite else "🤍", 
                                font=("Arial", 16), bg=COLORS["white"], 
                                borderwidth=2, relief="raised", cursor="hand2",
                                fg=fav_color,
                                command=self.toggle_favorite)
        self.fav_btn.pack(side="left", padx=5)
        
        # Кнопка корзины
        self.cart_btn = tk.Button(btn_frame, text="🛒", 
                                 font=("Arial", 16), bg=COLORS["white"], 
                                 borderwidth=2, relief="raised", cursor="hand2",
                                fg=COLORS["primary"],
                                command=self.add_to_cart)
        self.cart_btn.pack(side="left", padx=5)
        
        # Кнопка покупки
        buy_btn = tk.Button(btn_frame, text="Купить", font=FONTS["body"], 
                           bg=COLORS["primary"], fg="white", padx=20, pady=8,
                           borderwidth=0, cursor="hand2", relief="raised",
                           command=self.buy_now)
        buy_btn.pack(side="left", padx=5)
    
    def toggle_favorite(self):
        if not self.user_id or not self.db:
            messagebox.showwarning("Внимание", "Войдите в аккаунт, чтобы добавить в избранное")
            return
        
        if self.is_favorite:
            self.db.remove_from_favorites(self.user_id, self.product[0])
            self.fav_btn.config(text="🤍", fg=COLORS["gray"])
            self.is_favorite = False
        else:
            self.db.add_to_favorites(self.user_id, self.product[0])
            self.fav_btn.config(text="❤️", fg=COLORS["secondary"])
            self.is_favorite = True
        
        if self.on_favorite_change:
            self.on_favorite_change()
    
    def add_to_cart(self):
        if not self.user_id:
            messagebox.showwarning("Внимание", "Войдите в аккаунт, чтобы добавить в корзину")
            return
        
        if self.db.add_to_cart(self.user_id, self.product[0]):
            messagebox.showinfo("Успех", "Товар добавлен в корзину!")
            if self.on_cart_change:
                self.on_cart_change()
        else:
            messagebox.showerror("Ошибка", "Не удалось добавить товар в корзину")
    
    def buy_now(self):
        if not self.user_id:
            messagebox.showwarning("Внимание", "Войдите в аккаунт, чтобы совершить покупку")
            return
        
        dialog = BuyDialog(self.winfo_toplevel(), self.product, self.user_id, self.db)
        dialog.grab_set()

class BuyDialog(tk.Toplevel):
    def __init__(self, parent, product, user_id, db):
        super().__init__(parent)
        self.product = product
        self.user_id = user_id
        self.db = db
        
        self.title("Быстрая покупка")
        self.geometry("450x350")
        self.configure(bg=COLORS["light"])
        self.resizable(False, False)
        
        self.create_widgets()
    
    def create_widgets(self):
        tk.Label(self, text="Быстрая покупка", font=FONTS["h1"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=20)
        
        # Название товара
        tk.Label(self, text=self.product[1], font=FONTS["body"], 
                bg=COLORS["light"], fg=COLORS["dark_gray"]).pack()
        
        # Цена в рублях
        price_usd = self.product[3]
        price_rub = usd_to_rub(price_usd)
        if self.product[8] > 0:
            new_price_usd = price_usd * (1 - self.product[8]/100)
            new_price_rub = usd_to_rub(new_price_usd)
            price_text = f"Цена: {format_rubles(price_rub)} → {format_rubles(new_price_rub)}"
        else:
            price_text = f"Цена: {format_rubles(price_rub)}"
        
        tk.Label(self, text=price_text, font=FONTS["body"], 
                bg=COLORS["light"], fg=COLORS["primary"]).pack(pady=10)
        
        # Количество
        qty_frame = tk.Frame(self, bg=COLORS["light"])
        qty_frame.pack(pady=20)
        
        tk.Label(qty_frame, text="Количество:", font=FONTS["body"], 
                bg=COLORS["light"]).pack(side="left", padx=(0, 10))
        
        self.qty_var = tk.IntVar(value=1)
        qty_spin = tk.Spinbox(qty_frame, from_=1, to=self.product[6], 
                             textvariable=self.qty_var, font=FONTS["body"], 
                             width=5)
        qty_spin.pack(side="left")
        
        self.total_var = tk.StringVar()
        self.calculate_total()
        self.qty_var.trace("w", lambda *args: self.calculate_total())
        
        tk.Label(self, textvariable=self.total_var, font=FONTS["h2"], 
                bg=COLORS["light"], fg=COLORS["success"]).pack(pady=10)
        
        # Кнопки
        btn_frame = tk.Frame(self, bg=COLORS["light"])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="В корзину", font=FONTS["body"], 
                 bg=COLORS["accent"], fg="white", 
                 padx=25, pady=10, command=self.add_to_cart,
                 relief="raised", borderwidth=2).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Купить сейчас", font=FONTS["body"], 
                 bg=COLORS["success"], fg="white", 
                 padx=25, pady=10, command=self.buy_now,
                 relief="raised", borderwidth=2).pack(side="left", padx=5)
    
    def calculate_total(self):
        qty = self.qty_var.get()
        price_usd = self.product[3] * (1 - self.product[8]/100)
        total_usd = price_usd * qty
        total_rub = usd_to_rub(total_usd)
        self.total_var.set(f"Итого: {format_rubles(total_rub)}")
    
    def add_to_cart(self):
        if self.db.add_to_cart(self.user_id, self.product[0], self.qty_var.get()):
            messagebox.showinfo("Успех", "Товар добавлен в корзину!")
            self.destroy()
    
    def buy_now(self):
        if self.db.add_to_cart(self.user_id, self.product[0], self.qty_var.get()):
            parent = self.winfo_toplevel()
            app = parent.winfo_children()[0]
            app.show_cart()
            self.destroy()

class CartItem(tk.Frame):
    def __init__(self, parent, cart_item, db, user_id, on_update):
        super().__init__(parent, bg=COLORS["light"], 
                        highlightbackground=COLORS["gray"], 
                        highlightthickness=1)
        
        self.cart_item = cart_item
        self.db = db
        self.user_id = user_id
        self.on_update = on_update
        self.cart_id = cart_item[0]
        
        self.create_widgets()
    
    def create_widgets(self):
        tk.Label(self, text=self.cart_item[6], font=("Arial", 30), 
                bg=COLORS["light"], fg=COLORS["primary"]).grid(row=0, column=0, rowspan=3, padx=15, pady=10)
        
        tk.Label(self, text=self.cart_item[3], font=FONTS["body"], 
                bg=COLORS["light"], fg=COLORS["dark"], 
                anchor="w").grid(row=0, column=1, sticky="w", pady=(10, 2))
        
        # Цена в рублях
        price_usd = self.cart_item[4] * (1 - self.cart_item[5]/100.0)
        price_rub = usd_to_rub(price_usd)
        tk.Label(self, text=format_rubles(price_rub), font=FONTS["h2"], 
                bg=COLORS["light"], fg=COLORS["success"]).grid(row=0, column=2, sticky="e", padx=20)
        
        qty_frame = tk.Frame(self, bg=COLORS["light"])
        qty_frame.grid(row=1, column=1, sticky="w", pady=5)
        
        tk.Label(qty_frame, text="Кол-во:", font=FONTS["small"], 
                bg=COLORS["light"]).pack(side="left", padx=(0, 10))
        
        self.qty_var = tk.IntVar(value=self.cart_item[2])
        self.qty_spin = tk.Spinbox(qty_frame, from_=1, to=self.cart_item[7], 
                                  textvariable=self.qty_var, font=FONTS["small"], 
                                  width=5, command=self.update_quantity)
        self.qty_spin.pack(side="left")
        
        # Итог в рублях
        item_total_usd = price_usd * self.cart_item[2]
        item_total_rub = usd_to_rub(item_total_usd)
        self.total_label = tk.Label(self, text=f"Всего: {format_rubles(item_total_rub)}", 
                                   font=FONTS["small"], bg=COLORS["light"], 
                                   fg=COLORS["dark_gray"])
        self.total_label.grid(row=1, column=2, sticky="e", padx=20)
        
        # Кнопка удаления
        remove_btn = tk.Button(self, text="🗑️ Удалить", font=FONTS["small"], 
                              bg=COLORS["light"], fg=COLORS["danger"],
                              borderwidth=2, relief="raised",
                              cursor="hand2", command=self.remove_item)
        remove_btn.grid(row=2, column=2, sticky="e", padx=20, pady=(0, 10))
        
        self.grid_columnconfigure(1, weight=1)
    
    def update_quantity(self):
        new_qty = int(self.qty_var.get())
        self.db.update_cart_item(self.cart_id, new_qty)
        
        price_usd = self.cart_item[4] * (1 - self.cart_item[5]/100.0)
        item_total_usd = price_usd * new_qty
        item_total_rub = usd_to_rub(item_total_usd)
        self.total_label.config(text=f"Всего: {format_rubles(item_total_rub)}")
        
        if self.on_update:
            self.on_update()
    
    def remove_item(self):
        self.db.remove_from_cart(self.cart_id)
        if self.on_update:
            self.on_update()
        self.destroy()

class CheckoutDialog(tk.Toplevel):
    def __init__(self, parent, db, user_id, cart_total, on_success):
        super().__init__(parent)
        self.db = db
        self.user_id = user_id
        self.cart_total = cart_total
        self.on_success = on_success
        
        self.title("Оформление заказа")
        self.geometry("500x700")
        self.configure(bg=COLORS["light"])
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        tk.Label(self, text="Оформление заказа", font=FONTS["h1"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=20)
        
        # Итоговая сумма в рублях
        total_rub = usd_to_rub(self.cart_total)
        total_frame = tk.Frame(self, bg=COLORS["white"], relief="solid", borderwidth=1)
        total_frame.pack(fill="x", padx=30, pady=10)
        
        tk.Label(total_frame, text=f"Итого к оплате: {format_rubles(total_rub)}", 
                font=FONTS["h2"], bg=COLORS["white"], 
                fg=COLORS["success"]).pack(pady=10)
        
        info_frame = tk.Frame(self, bg=COLORS["light"])
        info_frame.pack(fill="x", padx=30, pady=20)
        
        tk.Label(info_frame, text="Адрес доставки:", font=FONTS["body"], 
                bg=COLORS["light"], anchor="w").pack(fill="x", pady=(10, 5))
        
        self.address_entry = tk.Text(info_frame, height=3, font=FONTS["body"], 
                                    bg=COLORS["white"], relief="flat")
        self.address_entry.pack(fill="x", pady=(0, 15))
        self.address_entry.insert("1.0", "")
        
        tk.Label(info_frame, text="Телефон:", font=FONTS["body"], 
                bg=COLORS["light"], anchor="w").pack(fill="x", pady=(10, 5))
        
        self.phone_entry = tk.Entry(info_frame, font=FONTS["body"], 
                                   bg=COLORS["white"], relief="flat")
        self.phone_entry.pack(fill="x", pady=(0, 15))
        self.phone_entry.insert(0, "+7 (9  )")
        
        tk.Label(info_frame, text="Способ оплаты:", font=FONTS["body"], 
                bg=COLORS["light"], anchor="w").pack(fill="x", pady=(10, 5))
        
        self.payment_var = tk.StringVar(value="card")
        payment_frame = tk.Frame(info_frame, bg=COLORS["light"])
        payment_frame.pack(fill="x", pady=(0, 15))
        
        payments = [
            ("💳 Банковская карта", "card"),
            ("💵 Наличные при получении", "cash"),
            ("📱 Онлайн-оплата", "online")
        ]
        
        for text, value in payments:
            tk.Radiobutton(payment_frame, text=text, variable=self.payment_var, 
                          value=value, bg=COLORS["light"], 
                          font=FONTS["small"]).pack(anchor="w", pady=2)
        
        # Кнопки
        btn_frame = tk.Frame(self, bg=COLORS["light"])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Отмена", font=FONTS["body"], 
                 bg=COLORS["gray"], fg=COLORS["dark"], 
                 padx=30, pady=10, command=self.destroy,
                 relief="raised", borderwidth=2).pack(side="left", padx=10)
        
        tk.Button(btn_frame, text="Подтвердить заказ", font=FONTS["body"], 
                 bg=COLORS["success"], fg="white", 
                 padx=30, pady=10, command=self.confirm_order,
                 relief="raised", borderwidth=2).pack(side="left", padx=10)
    
    def confirm_order(self):
        address = self.address_entry.get("1.0", "end-1c").strip()
        phone = self.phone_entry.get().strip()
        payment = self.payment_var.get()
        
        if not address or not phone:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
        
        order_id = self.db.create_order(self.user_id, address, phone, payment)
        
        if order_id:
            messagebox.showinfo("Успех", f"Заказ #{order_id} оформлен!\nСпасибо за покупку!")
            self.destroy()
            if self.on_success:
                self.on_success()
        else:
            messagebox.showerror("Ошибка", "Не удалось оформить заказ")

class LoginDialog(tk.Toplevel):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.title("Вход в систему")
        self.geometry("400x550")
        self.configure(bg=COLORS["light"])
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Заголовок
        title_frame = tk.Frame(self, bg=COLORS["primary"])
        title_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(title_frame, text="ВХОД В АККАУНТ", font=("Arial", 20, "bold"), 
                bg=COLORS["primary"], fg="white", pady=20).pack()
        
        # Поля ввода
        input_frame = tk.Frame(self, bg=COLORS["light"])
        input_frame.pack(pady=20, padx=40)

        # Email
        email_label = tk.Label(input_frame, text="EMAIL:", font=FONTS["body"], 
                              bg=COLORS["light"], fg=COLORS["dark"], anchor="w")
        email_label.pack(fill="x", pady=(10, 5))
        
        self.email_entry = tk.Entry(input_frame, font=FONTS["body"], 
                                   bg=COLORS["white"], relief="solid", 
                                   insertbackground=COLORS["primary"],
                                   borderwidth=2)
        self.email_entry.pack(fill="x", pady=(0, 15), ipady=8)
        self.email_entry.insert(0, "user@familia.ru")
        
        # Пароль
        pass_label = tk.Label(input_frame, text="ПАРОЛЬ:", font=FONTS["body"], 
                             bg=COLORS["light"], fg=COLORS["dark"], anchor="w")
        pass_label.pack(fill="x", pady=(10, 5))
        
        self.password_entry = tk.Entry(input_frame, font=FONTS["body"], 
                                      bg=COLORS["white"], relief="solid", 
                                      insertbackground=COLORS["primary"], show="*",
                                      borderwidth=2)
        self.password_entry.pack(fill="x", pady=(0, 15), ipady=8)
        self.password_entry.insert(0, "user123")
        
        # Кнопка входа
        btn_frame = tk.Frame(self, bg=COLORS["light"])
        btn_frame.pack(pady=20)
        
        login_btn = tk.Button(btn_frame, text="🚀 ВОЙТИ", font=("Arial", 16, "bold"), 
                             bg=COLORS["success"], fg="white", 
                             padx=50, pady=15, borderwidth=0,
                             cursor="hand2", relief="raised",
                             command=self.login)
        login_btn.pack()
        
        # Кнопка регистрации
        reg_btn = tk.Button(btn_frame, text="📝 РЕГИСТРАЦИЯ", font=("Arial", 12), 
                           bg=COLORS["primary_light"], fg="white", 
                           padx=30, pady=10, borderwidth=0,
                           cursor="hand2", relief="raised",
                           command=self.show_register)
        reg_btn.pack(pady=10)
        
        # Эффект при наведении
        def on_enter(e, btn, color):
            btn.config(bg=COLORS["primary"])
        def on_leave(e, btn, color):
            btn.config(bg=color)
        
        login_btn.bind("<Enter>", lambda e: on_enter(e, login_btn, COLORS["success"]))
        login_btn.bind("<Leave>", lambda e: on_leave(e, login_btn, COLORS["success"]))
        reg_btn.bind("<Enter>", lambda e: on_enter(e, reg_btn, COLORS["primary_light"]))
        reg_btn.bind("<Leave>", lambda e: on_leave(e, reg_btn, COLORS["primary_light"]))
        
        # Тестовые аккаунты
        test_frame = tk.Frame(self, bg=COLORS["white"], relief="solid", borderwidth=1)
        test_frame.pack(pady=20, padx=20, fill="x")
        
        tk.Label(test_frame, text="📋 Тестовые аккаунты:", 
                font=FONTS["small"], bg=COLORS["white"]).pack(pady=10)
        
        tk.Label(test_frame, text="👑 Админ: admin@familia.ru / admin123", 
                font=FONTS["small"], bg=COLORS["white"], 
                fg=COLORS["dark_gray"]).pack()
        tk.Label(test_frame, text="👤 Пользователь: user@familia.ru / user123", 
                font=FONTS["small"], bg=COLORS["white"], 
                fg=COLORS["dark_gray"]).pack(pady=(0, 10))
    
    def login(self):
        email = self.email_entry.get()
        password = self.password_entry.get()
        
        if self.app.login(email, password):
            self.destroy()
    
    def show_register(self):
        self.destroy()
        RegisterDialog(self.app.root, self.app)

class RegisterDialog(tk.Toplevel):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.title("Регистрация")
        self.geometry("500x550")
        self.configure(bg=COLORS["light"])
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Заголовок
        title_frame = tk.Frame(self, bg=COLORS["primary"])
        title_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(title_frame, text="РЕГИСТРАЦИЯ", font=("Arial", 20, "bold"), 
                bg=COLORS["primary"], fg="white", pady=20).pack()
        
        # Поля ввода
        input_frame = tk.Frame(self, bg=COLORS["light"])
        input_frame.pack(pady=20, padx=40)
        
        fields = [
            ("ФИО:", "full_name"),
            ("Email:", "email"),
            ("Пароль:", "password"),
            ("Повторите пароль:", "confirm_password")
        ]
        
        self.entries = {}
        
        for label_text, field_name in fields:
            frame = tk.Frame(input_frame, bg=COLORS["light"])
            frame.pack(fill="x", pady=8)
            
            tk.Label(frame, text=label_text, font=FONTS["body"], 
                    bg=COLORS["light"], fg=COLORS["dark"], 
                    width=20, anchor="w").pack(side="left")
            
            if "password" in field_name:
                entry = tk.Entry(frame, font=FONTS["body"], 
                               bg=COLORS["white"], relief="solid", 
                               insertbackground=COLORS["primary"], show="*",
                               borderwidth=2)
            else:
                entry = tk.Entry(frame, font=FONTS["body"], 
                               bg=COLORS["white"], relief="solid", 
                               insertbackground=COLORS["primary"],
                               borderwidth=2)
            
            entry.pack(side="left", fill="x", expand=True, ipady=6)
            self.entries[field_name] = entry
        
        # Кнопки
        btn_frame = tk.Frame(self, bg=COLORS["light"])
        btn_frame.pack(pady=30)
        
        back_btn = tk.Button(btn_frame, text="← Назад", font=("Arial", 12), 
                           bg=COLORS["gray"], fg=COLORS["dark"], 
                           padx=30, pady=12, borderwidth=0,
                           cursor="hand2", relief="raised",
                           command=self.show_login)
        back_btn.pack(side="left", padx=10)
        
        register_btn = tk.Button(btn_frame, text="✅ ЗАРЕГИСТРИРОВАТЬСЯ", 
                               font=("Arial", 14, "bold"), 
                               bg=COLORS["success"], fg="white", 
                               padx=30, pady=15, borderwidth=0,
                               cursor="hand2", relief="raised",
                               command=self.register)
        register_btn.pack(side="left", padx=10)
        
        # Эффект при наведении
        register_btn.bind("<Enter>", lambda e: register_btn.config(bg=COLORS["primary"]))
        register_btn.bind("<Leave>", lambda e: register_btn.config(bg=COLORS["success"]))
    
    def show_login(self):
        self.destroy()
        LoginDialog(self.app.root, self.app)
    
    def register(self):
        # Получаем данные из полей
        full_name = self.entries["full_name"].get().strip()
        email = self.entries["email"].get().strip()
        password = self.entries["password"].get()
        confirm_password = self.entries["confirm_password"].get()
        
        # Валидация
        if not all([full_name, email, password, confirm_password]):
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены")
            return
        
        if len(password) < 6:
            messagebox.showerror("Ошибка", "Пароль должен быть не менее 6 символов")
            return
        
        if password != confirm_password:
            messagebox.showerror("Ошибка", "Пароли не совпадают")
            return
        
        # Проверка email
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            messagebox.showerror("Ошибка", "Введите корректный email")
            return
        
        # Регистрация
        success, message = self.app.db.register_user(email, password, full_name)
        
        if success:
            messagebox.showinfo("Успех", message)
            # Автоматически входим после регистрации
            if self.app.login(email, password):
                self.destroy()
        else:
            messagebox.showerror("Ошибка", message)

class ProfileDialog(tk.Toplevel):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.title("Мой профиль")
        self.geometry("500x650")
        self.configure(bg=COLORS["light"])
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Заголовок
        title_frame = tk.Frame(self, bg=COLORS["primary"])
        title_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(title_frame, text="МОЙ ПРОФИЛЬ", font=("Arial", 20, "bold"), 
                bg=COLORS["primary"], fg="white", pady=20).pack()
        
        # Информация о пользователе
        info_frame = tk.Frame(self, bg=COLORS["light"])
        info_frame.pack(pady=20, padx=40)
        
        user_data = self.app.user_data
        
        tk.Label(info_frame, text=f"👤 {user_data[3]}", 
                font=FONTS["h1"], bg=COLORS["light"], 
                fg=COLORS["dark"]).pack(pady=10)
        
        tk.Label(info_frame, text=f"Email: {user_data[1]}", 
                font=FONTS["body"], bg=COLORS["light"], 
                fg=COLORS["dark_gray"]).pack(pady=5)
        
        # Статистика
        stats_frame = tk.Frame(self, bg=COLORS["white"], relief="solid", borderwidth=1)
        stats_frame.pack(pady=20, padx=40, fill="x")
        
        tk.Label(stats_frame, text="📊 Статистика", 
                font=FONTS["h2"], bg=COLORS["white"]).pack(pady=10)
        
        # Получаем статистику
        cart_count = self.app.db.get_cart_count(user_data[0])
        orders = self.app.db.get_orders(user_data[0])
        favorites = self.app.db.get_favorites(user_data[0])
        
        stats = [
            ("🛒 Товаров в корзине", str(cart_count)),
            ("📦 Заказов", str(len(orders))),
            ("❤️ Избранных товаров", str(len(favorites))),
            ("👑 Статус", "Администратор" if user_data[4] == 1 else "Пользователь")
        ]
        
        for text, value in stats:
            stat_frame = tk.Frame(stats_frame, bg=COLORS["white"])
            stat_frame.pack(fill="x", padx=20, pady=5)
            
            tk.Label(stat_frame, text=text, font=FONTS["body"], 
                    bg=COLORS["white"], width=20, anchor="w").pack(side="left")
            tk.Label(stat_frame, text=value, font=FONTS["body"], 
                    bg=COLORS["white"], fg=COLORS["success"]).pack(side="right")
        
        # Кнопки
        btn_frame = tk.Frame(self, bg=COLORS["light"])
        btn_frame.pack(pady=20)
        
        edit_btn = tk.Button(btn_frame, text="✏️ Редактировать профиль", 
                           font=FONTS["body"], bg=COLORS["accent"], 
                           fg="white", padx=20, pady=10,
                           cursor="hand2", relief="raised",
                           command=self.edit_profile)
        edit_btn.pack(side="left", padx=5)
        
        logout_btn = tk.Button(btn_frame, text="🚪 Выйти", 
                             font=FONTS["body"], bg=COLORS["danger"], 
                             fg="white", padx=30, pady=10,
                             cursor="hand2", relief="raised",
                             command=self.logout)
        logout_btn.pack(side="left", padx=5)
    
    def edit_profile(self):
        # Диалог редактирования профиля
        EditProfileDialog(self.app.root, self.app)
        self.destroy()
    
    def logout(self):
        self.app.logout()
        self.destroy()

class EditProfileDialog(tk.Toplevel):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.title("Редактировать профиль")
        self.geometry("500x500")
        self.configure(bg=COLORS["light"])
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Заголовок
        title_frame = tk.Frame(self, bg=COLORS["primary"])
        title_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(title_frame, text="РЕДАКТИРОВАНИЕ ПРОФИЛЯ", font=("Arial", 18, "bold"), 
                bg=COLORS["primary"], fg="white", pady=15).pack()
        
        # Поля ввода
        input_frame = tk.Frame(self, bg=COLORS["light"])
        input_frame.pack(pady=20, padx=40)
        
        user_data = self.app.user_data
        
        fields = [
            ("ФИО:", "full_name", user_data[3]),
            ("Email:", "email", user_data[1])
        ]
        
        self.entries = {}
        
        for label_text, field_name, default_value in fields:
            frame = tk.Frame(input_frame, bg=COLORS["light"])
            frame.pack(fill="x", pady=12)
            
            tk.Label(frame, text=label_text, font=FONTS["body"], 
                    bg=COLORS["light"], fg=COLORS["dark"], 
                    width=15, anchor="w").pack(side="left")
            
            entry = tk.Entry(frame, font=FONTS["body"], 
                           bg=COLORS["white"], relief="solid", 
                           insertbackground=COLORS["primary"],
                           borderwidth=2)
            entry.pack(side="left", fill="x", expand=True, ipady=6)
            entry.insert(0, default_value)
            self.entries[field_name] = entry
        
        # Пароль (опционально)
        pass_frame = tk.Frame(input_frame, bg=COLORS["light"])
        pass_frame.pack(fill="x", pady=12)
        
        tk.Label(pass_frame, text="Новый пароль:", font=FONTS["body"], 
                bg=COLORS["light"], fg=COLORS["dark"], 
                width=15, anchor="w").pack(side="left")
        
        self.password_entry = tk.Entry(pass_frame, font=FONTS["body"], 
                                      bg=COLORS["white"], relief="solid", 
                                      insertbackground=COLORS["primary"], show="*",
                                      borderwidth=2)
        self.password_entry.pack(side="left", fill="x", expand=True, ipady=6)
        
        # Кнопки
        btn_frame = tk.Frame(self, bg=COLORS["light"])
        btn_frame.pack(pady=30)
        
        cancel_btn = tk.Button(btn_frame, text="Отмена", font=FONTS["body"], 
                             bg=COLORS["gray"], fg=COLORS["dark"], 
                             padx=30, pady=12, borderwidth=0,
                             cursor="hand2", relief="raised",
                             command=self.destroy)
        cancel_btn.pack(side="left", padx=10)
        
        save_btn = tk.Button(btn_frame, text="💾 СОХРАНИТЬ", 
                           font=("Arial", 14, "bold"), 
                           bg=COLORS["success"], fg="white", 
                           padx=30, pady=15, borderwidth=0,
                           cursor="hand2", relief="raised",
                           command=self.save_profile)
        save_btn.pack(side="left", padx=10)
        
        # Эффект при наведении
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg=COLORS["primary"]))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=COLORS["success"]))
    
    def save_profile(self):
        full_name = self.entries["full_name"].get().strip()
        email = self.entries["email"].get().strip()
        new_password = self.password_entry.get()
        
        if not full_name:
            messagebox.showerror("Ошибка", "Введите ФИО")
            return
        
        # Проверка email
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if email and not re.match(email_regex, email):
            messagebox.showerror("Ошибка", "Введите корректный email")
            return
        
        # Обновление профиля
        success = self.app.db.update_user_profile(self.app.current_user, email, full_name)
        
        if success:
            # Обновляем пароль, если указан новый
            if new_password:
                if len(new_password) < 6:
                    messagebox.showerror("Ошибка", "Пароль должен быть не менее 6 символов")
                    return
                
                self.app.db.cursor.execute('''
                    UPDATE users SET password = ? WHERE id = ?
                ''', (new_password, self.app.current_user))
                self.app.db.conn.commit()
            
            # Обновляем данные в приложении
            self.app.db.cursor.execute('SELECT * FROM users WHERE id = ?', (self.app.current_user,))
            self.app.user_data = self.app.db.cursor.fetchone()
            self.app.user_btn.config(text=f"👤 {self.app.user_data[3]}")
            
            messagebox.showinfo("Успех", "Профиль обновлен!")
            self.destroy()
            ProfileDialog(self.app.root, self.app)
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить профиль")

class FamiliaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Familia - Интернет-магазин")
        self.root.geometry("1400x800")
        self.root.configure(bg=COLORS["light"])
        
        self.db = Database()
        self.current_user = None
        self.user_data = None
        
        self.create_widgets()
        self.show_home_page()
    
    def create_widgets(self):
        self.header = tk.Frame(self.root, bg=COLORS["sidebar"], height=80)
        self.header.pack(side="top", fill="x", padx=0, pady=0)
        
        logo_frame = tk.Frame(self.header, bg=COLORS["sidebar"])
        logo_frame.pack(side="left", padx=30, pady=20)
        
        tk.Label(logo_frame, text="🛍️", font=("Arial", 30), 
                bg=COLORS["sidebar"], fg="white").pack(side="left")
        tk.Label(logo_frame, text="FAMILIA", font=FONTS["title"], 
                bg=COLORS["sidebar"], fg="white").pack(side="left", padx=10)
        
        search_frame = tk.Frame(self.header, bg=COLORS["sidebar"])
        search_frame.pack(side="left", padx=50, pady=20)
        
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                                    font=FONTS["body"], width=40, 
                                    bg=COLORS["light"], relief="solid", 
                                    insertbackground=COLORS["primary"])
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<Return>", lambda e: self.perform_search())
        
        search_btn = tk.Button(search_frame, text="🔍 Поиск", font=FONTS["body"], 
                              bg=COLORS["primary"], fg="white", 
                              padx=15, pady=5, borderwidth=0,
                              cursor="hand2", relief="raised",
                              command=self.perform_search)
        search_btn.pack(side="left")
        
        self.user_frame = tk.Frame(self.header, bg=COLORS["sidebar"])
        self.user_frame.pack(side="right", padx=30, pady=20)
        
        # КНОПКА ВХОДА/ПРОФИЛЯ
        self.user_btn = tk.Button(self.user_frame, text="👤 ВОЙТИ", 
                                 font=("Arial", 12, "bold"), 
                                 bg=COLORS["success"], fg="white", 
                                 padx=25, pady=10, borderwidth=0,
                                 cursor="hand2", relief="raised",
                                 command=self.show_login_or_profile)
        self.user_btn.pack(side="left", padx=5)
        
        # КНОПКА КОРЗИНЫ
        self.cart_btn = tk.Button(self.user_frame, text="🛒 КОРЗИНА", 
                                 font=("Arial", 12, "bold"), 
                                 bg=COLORS["secondary"], fg="white", 
                                 padx=25, pady=10, borderwidth=0,
                                 cursor="hand2", relief="raised",
                                 command=self.show_cart)
        self.cart_btn.pack(side="left", padx=5)
        
        main_container = tk.Frame(self.root, bg=COLORS["light"])
        main_container.pack(fill="both", expand=True)
        
        self.sidebar = tk.Frame(main_container, bg=COLORS["white"], width=250)
        self.sidebar.pack(side="left", fill="y", padx=(0, 1))
        
        self.content = tk.Frame(main_container, bg=COLORS["light"])
        self.content.pack(side="right", fill="both", expand=True, padx=20, pady=20)
        
        self.create_menu()
    
    def create_menu(self):
        for widget in self.sidebar.winfo_children():
            widget.destroy()
        
        tk.Label(self.sidebar, text="МЕНЮ", font=FONTS["h1"], 
                bg=COLORS["white"], fg=COLORS["dark_gray"]).pack(pady=(20, 10))
        
        menu_items = [
            ("🏠 Главная", self.show_home_page),
            ("📦 Все товары", lambda: self.show_category("Все категории")),
            ("📱 Телефоны", lambda: self.show_category("Телефоны")),
            ("💻 Ноутбуки", lambda: self.show_category("Ноутбуки")),
            ("📺 Телевизоры", lambda: self.show_category("Телевизоры")),
            ("🎮 Консоли", lambda: self.show_category("Консоли")),
            ("👟 Обувь", lambda: self.show_category("Обувь")),
            ("👕 Одежда", lambda: self.show_category("Одежда")),
            ("🔥 Акции", self.show_discounts),
            ("❤️ Избранное", self.show_favorites),
            ("🛒 Корзина", self.show_cart),
            ("📋 Мои заказы", self.show_orders)
        ]
        
        for text, command in menu_items:
            btn = tk.Button(self.sidebar, text=text, font=FONTS["body"], 
                          bg=COLORS["white"], fg=COLORS["dark"], 
                          anchor="w", padx=20, pady=12, borderwidth=1,
                          relief="flat", cursor="hand2",
                          command=command)
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORS["primary_light"], fg="white"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLORS["white"], fg=COLORS["dark"]))
        
        # Добавляем кнопку профиля, если пользователь авторизован
        if self.current_user:
            tk.Frame(self.sidebar, height=2, bg=COLORS["gray"]).pack(fill="x", pady=20)
            
            profile_btn = tk.Button(self.sidebar, text="👤 Мой профиль", 
                                  font=FONTS["body"], bg=COLORS["primary"], 
                                  fg="white", anchor="w", padx=20, pady=12,
                                  borderwidth=0, cursor="hand2",
                                  command=self.show_profile)
            profile_btn.pack(fill="x")
            
            if self.user_data and self.user_data[4] == 1:
                admin_btn = tk.Button(self.sidebar, text="👑 Админ-панель", 
                                    font=FONTS["body"], bg=COLORS["warning"], 
                                    fg="white", anchor="w", padx=20, pady=12,
                                    borderwidth=0, cursor="hand2",
                                    command=self.show_admin_panel)
                admin_btn.pack(fill="x", pady=5)
            
            logout_btn = tk.Button(self.sidebar, text="🚪 Выйти", 
                                 font=FONTS["body"], bg=COLORS["danger"], 
                                 fg="white", anchor="w", padx=20, pady=12,
                                 borderwidth=0, cursor="hand2",
                                 command=self.logout)
            logout_btn.pack(fill="x", pady=(5, 20))
    
    def show_login_or_profile(self):
        if self.current_user:
            self.show_profile()
        else:
            self.show_login()
    
    def show_profile(self):
        if not self.current_user:
            self.show_login()
            return
        ProfileDialog(self.root, self)
    
    def update_cart_counter(self):
        if self.current_user:
            count = self.db.get_cart_count(self.current_user)
            if count > 0:
                self.cart_btn.config(text=f"🛒 КОРЗИНА ({count})")
            else:
                self.cart_btn.config(text="🛒 КОРЗИНА")
    
    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def show_home_page(self):
        self.clear_content()
        
        welcome_text = "Добро пожаловать в Familia!"
        if self.current_user:
            welcome_text = f"Рады видеть вас, {self.user_data[3]}!"
        
        tk.Label(self.content, text=welcome_text, font=FONTS["title"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=(0, 30))
        
        banner = tk.Frame(self.content, bg=COLORS["primary"], height=150)
        banner.pack(fill="x", pady=(0, 30))
        
        tk.Label(banner, text="🎁 СКИДКИ ДО 85%!", font=("Arial", 32, "bold"), 
                bg=COLORS["primary"], fg="white").pack(pady=30)
        
        tk.Label(self.content, text="🔥 Популярные товары", font=FONTS["h1"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(anchor="w", pady=(0, 20))
        
        self.show_products(self.db.get_products()[:8])
    
    def show_products(self, products):
        canvas = tk.Canvas(self.content, bg=COLORS["light"], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content, orient="vertical", command=canvas.yview)
        
        products_frame = tk.Frame(canvas, bg=COLORS["light"])
        
        canvas.create_window((0, 0), window=products_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for i, product in enumerate(products):
            row = i // 4
            col = i % 4
            
            card = ProductCard(products_frame, product, self.current_user, self.db, 
                             self.update_cart_counter, self.update_favorites_count)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        for i in range((len(products) + 3) // 4):
            products_frame.rowconfigure(i, weight=1)
        for i in range(4):
            products_frame.columnconfigure(i, weight=1)
        
        products_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def show_cart(self):
        if not self.current_user:
            messagebox.showinfo("Внимание", "Войдите в аккаунт, чтобы увидеть корзину")
            self.show_login()
            return
        
        self.clear_content()
        
        tk.Label(self.content, text="🛒 Корзина покупок", font=FONTS["title"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=(0, 30))
        
        cart_items = self.db.get_cart(self.current_user)
        
        if not cart_items:
            tk.Label(self.content, text="Ваша корзина пуста", 
                    font=FONTS["h2"], bg=COLORS["light"], 
                    fg=COLORS["dark_gray"]).pack(pady=50)
            
            tk.Button(self.content, text="Перейти к покупкам", 
                     font=FONTS["body"], bg=COLORS["primary"], 
                     fg="white", padx=30, pady=15,
                     command=self.show_home_page).pack(pady=20)
            return
        
        main_cart_frame = tk.Frame(self.content, bg=COLORS["light"])
        main_cart_frame.pack(fill="both", expand=True)
        
        left_frame = tk.Frame(main_cart_frame, bg=COLORS["light"])
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        header_frame = tk.Frame(left_frame, bg=COLORS["white"], height=50)
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="Товары в корзине", font=FONTS["h2"], 
                bg=COLORS["white"], fg=COLORS["dark"]).pack(side="left", padx=20, pady=15)
        
        items_canvas = tk.Canvas(left_frame, bg=COLORS["light"], highlightthickness=0)
        items_scrollbar = tk.Scrollbar(left_frame, orient="vertical", command=items_canvas.yview)
        items_frame = tk.Frame(items_canvas, bg=COLORS["light"])
        
        items_canvas.create_window((0, 0), window=items_frame, anchor="nw")
        items_canvas.configure(yscrollcommand=items_scrollbar.set)
        
        for item in cart_items:
            cart_item_widget = CartItem(items_frame, item, self.db, 
                                       self.current_user, self.update_cart_display)
            cart_item_widget.pack(fill="x", pady=5)
        
        items_frame.update_idletasks()
        items_canvas.config(scrollregion=items_canvas.bbox("all"))
        
        items_canvas.pack(side="left", fill="both", expand=True)
        items_scrollbar.pack(side="right", fill="y")
        
        right_frame = tk.Frame(main_cart_frame, bg=COLORS["white"], width=300)
        right_frame.pack(side="right", fill="y", padx=(20, 0))
        right_frame.pack_propagate(False)
        
        tk.Label(right_frame, text="Итоги заказа", font=FONTS["h2"], 
                bg=COLORS["white"], fg=COLORS["dark"]).pack(pady=20)
        
        # Расчет в рублях
        subtotal_usd = self.db.get_cart_total(self.current_user)
        subtotal_rub = usd_to_rub(subtotal_usd)
        shipping_rub = 500 if subtotal_usd < 50 else 0  # Бесплатная доставка от $50
        tax_rub = subtotal_rub * 0.10  # 10% налог
        total_rub = subtotal_rub + shipping_rub + tax_rub
        
        details_frame = tk.Frame(right_frame, bg=COLORS["white"])
        details_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(details_frame, text="Промежуточный итог:", 
                font=FONTS["body"], bg=COLORS["white"], 
                fg=COLORS["dark_gray"]).grid(row=0, column=0, sticky="w", pady=5)
        tk.Label(details_frame, text=format_rubles(subtotal_rub), 
                font=FONTS["body"], bg=COLORS["white"]).grid(row=0, column=1, sticky="e", pady=5)
        
        tk.Label(details_frame, text="Доставка:", 
                font=FONTS["body"], bg=COLORS["white"], 
                fg=COLORS["dark_gray"]).grid(row=1, column=0, sticky="w", pady=5)
        tk.Label(details_frame, text=format_rubles(shipping_rub), 
                font=FONTS["body"], bg=COLORS["white"]).grid(row=1, column=1, sticky="e", pady=5)
        
        tk.Label(details_frame, text="Налог (10%):", 
                font=FONTS["body"], bg=COLORS["white"], 
                fg=COLORS["dark_gray"]).grid(row=2, column=0, sticky="w", pady=5)
        tk.Label(details_frame, text=format_rubles(tax_rub), 
                font=FONTS["body"], bg=COLORS["white"]).grid(row=2, column=1, sticky="e", pady=5)
        
        tk.Frame(details_frame, height=2, bg=COLORS["gray"]).grid(row=3, column=0, columnspan=2, sticky="we", pady=10)
        
        tk.Label(details_frame, text="ИТОГО:", 
                font=FONTS["h2"], bg=COLORS["white"], 
                fg=COLORS["dark"]).grid(row=4, column=0, sticky="w", pady=5)
        tk.Label(details_frame, text=format_rubles(total_rub), 
                font=FONTS["h2"], bg=COLORS["white"], 
                fg=COLORS["success"]).grid(row=4, column=1, sticky="e", pady=5)
        
        details_frame.columnconfigure(0, weight=1)
        details_frame.columnconfigure(1, weight=0)
        
        actions_frame = tk.Frame(right_frame, bg=COLORS["white"])
        actions_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(actions_frame, text="🔄 Обновить корзину", 
                 font=FONTS["body"], bg=COLORS["gray"], 
                 fg=COLORS["dark"], padx=20, pady=10,
                 relief="raised", borderwidth=2,
                 command=self.update_cart_display).pack(fill="x", pady=5)
        
        tk.Button(actions_frame, text="🗑️ Очистить корзину", 
                 font=FONTS["body"], bg=COLORS["danger"], 
                 fg="white", padx=20, pady=10,
                 relief="raised", borderwidth=2,
                 command=self.clear_cart).pack(fill="x", pady=5)
        
        checkout_btn = tk.Button(actions_frame, text="🚀 Оформить заказ", 
                               font=FONTS["h2"], bg=COLORS["success"], 
                               fg="white", padx=20, pady=15,
                               relief="raised", borderwidth=2,
                               command=self.checkout)
        checkout_btn.pack(fill="x", pady=(10, 0))
    
    def update_cart_display(self):
        self.update_cart_counter()
        self.show_cart()
    
    def clear_cart(self):
        if messagebox.askyesno("Подтверждение", "Очистить всю корзину?"):
            self.db.clear_cart(self.current_user)
            self.update_cart_counter()
            self.show_cart()
    
    def checkout(self):
        cart_total = self.db.get_cart_total(self.current_user)
        if cart_total > 0:
            dialog = CheckoutDialog(self.root, self.db, self.current_user, 
                                  cart_total, self.on_order_success)
            dialog.grab_set()
        else:
            messagebox.showwarning("Корзина пуста", "Добавьте товары в корзину")
    
    def on_order_success(self):
        self.update_cart_counter()
        self.show_orders()
    
    def show_category(self, category):
        self.clear_content()
        
        tk.Label(self.content, text=category, font=FONTS["title"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=(0, 30))
        
        products = self.db.get_products(category=category)
        self.show_products(products)
    
    def show_discounts(self):
        self.clear_content()
        
        tk.Label(self.content, text="🔥 Товары со скидкой", font=FONTS["title"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=(0, 30))
        
        all_products = self.db.get_products()
        discounted = [p for p in all_products if p[8] > 0]
        
        if discounted:
            self.show_products(discounted)
        else:
            tk.Label(self.content, text="Нет товаров со скидкой", 
                    font=FONTS["body"], bg=COLORS["light"]).pack(pady=50)
    
    def show_favorites(self):
        if not self.current_user:
            messagebox.showinfo("Внимание", "Войдите в аккаунт, чтобы увидеть избранное")
            self.show_login()
            return
        
        self.clear_content()
        
        tk.Label(self.content, text="❤️ Избранное", font=FONTS["title"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=(0, 30))
        
        favorites = self.db.get_favorites(self.current_user)
        
        if favorites:
            self.show_products(favorites)
        else:
            tk.Label(self.content, text="Вы еще не добавили товары в избранное", 
                    font=FONTS["body"], bg=COLORS["light"]).pack(pady=50)
    
    def show_orders(self):
        if not self.current_user:
            messagebox.showinfo("Внимание", "Войдите в аккаунт, чтобы увидеть заказы")
            self.show_login()
            return
        
        self.clear_content()
        
        tk.Label(self.content, text="📋 Мои заказы", font=FONTS["title"], 
                bg=COLORS["light"], fg=COLORS["dark"]).pack(pady=(0, 30))
        
        orders = self.db.get_orders(self.current_user)
        
        if not orders:
            tk.Label(self.content, text="У вас пока нет заказов", 
                    font=FONTS["body"], bg=COLORS["light"]).pack(pady=50)
            return
        
        # Цены в рублях
        columns = ("ID", "Дата", "Товаров", "Сумма", "Статус")
        tree = ttk.Treeview(self.content, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        for order in orders:
            status_text = {
                'pending': '⏳ В обработке',
                'processing': '?? Обрабатывается',
                'shipped': '🚚 Отправлен',
                'delivered': '✅ Доставлен',
                'cancelled': '❌ Отменен'
            }.get(order[3], order[3])
            
            total_rub = usd_to_rub(order[2])
            
            tree.insert("", "end", values=(
                order[0], order[7], order[8], format_rubles(total_rub), status_text
            ))
        
        def show_order_details(event):
            item = tree.selection()[0]
            order_id = tree.item(item)['values'][0]
            self.show_order_details(order_id)
        
        tree.bind("<Double-1>", show_order_details)
        
        tree.pack(fill="both", expand=True)
    
    def show_order_details(self, order_id):
        self.clear_content()
        
        tk.Label(self.content, text=f"📦 Детали заказа #{order_id}", 
                font=FONTS["title"], bg=COLORS["light"]).pack(pady=(0, 30))
        
        items = self.db.get_order_items(order_id)
        
        if not items:
            tk.Label(self.content, text="Заказ не найден", 
                    font=FONTS["body"], bg=COLORS["light"]).pack(pady=50)
            return
        
        # Цены в рублях
        for item in items:
            item_frame = tk.Frame(self.content, bg=COLORS["white"], 
                                 highlightbackground=COLORS["gray"], 
                                 highlightthickness=1)
            item_frame.pack(fill="x", pady=5, padx=20)
            
            tk.Label(item_frame, text=item[4], font=("Arial", 24), 
                    bg=COLORS["white"], fg=COLORS["primary"]).pack(side="left", padx=20, pady=10)
            
            tk.Label(item_frame, text=item[3], font=FONTS["body"], 
                    bg=COLORS["white"], fg=COLORS["dark"]).pack(side="left", padx=10)
            
            item_total_rub = usd_to_rub(item[2] * item[3])
            tk.Label(item_frame, text=f"{item[2]} × {format_rubles(usd_to_rub(item[3]))} = {format_rubles(item_total_rub)}", 
                    font=FONTS["body"], bg=COLORS["white"], 
                    fg=COLORS["success"]).pack(side="right", padx=20)
        
        tk.Button(self.content, text="← Назад к заказам", 
                 font=FONTS["body"], bg=COLORS["primary"], 
                 fg="white", padx=20, pady=10,
                 command=self.show_orders).pack(pady=20)
    
    def show_admin_panel(self):
        if not self.current_user or not self.user_data or self.user_data[4] != 1:
            messagebox.showerror("Ошибка", "Требуются права администратора")
            return
        
        self.clear_content()
        
        notebook = ttk.Notebook(self.content)
        notebook.pack(fill="both", expand=True)
        
        products_tab = tk.Frame(notebook, bg=COLORS["light"])
        notebook.add(products_tab, text="📦 Товары")
        
        btn_frame = tk.Frame(products_tab, bg=COLORS["light"])
        btn_frame.pack(fill="x", pady=10)
        
        tk.Button(btn_frame, text="+ Добавить товар", font=FONTS["body"],
                 bg=COLORS["success"], fg="white", padx=15, pady=8,
                 command=self.add_product_dialog).pack(side="left", padx=5)
        
        columns = ("ID", "Название", "Цена", "Категория", "Остаток", "Скидка")
        tree = ttk.Treeview(products_tab, columns=columns, show="headings", height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        products = self.db.get_all_products()
        for product in products:
            price_rub = usd_to_rub(product[3])
            tree.insert("", "end", values=(
                product[0], product[1], format_rubles(price_rub), 
                product[4], product[6], f"{product[8]}%"
            ))
        
        scrollbar = tk.Scrollbar(products_tab, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tree_menu = tk.Menu(tree, tearoff=0)
        tree_menu.add_command(label="Редактировать", 
                             command=lambda: self.edit_product_dialog(tree))
        tree_menu.add_command(label="Удалить", 
                             command=lambda: self.delete_product(tree))
        
        tree.bind("<Button-3>", lambda e: tree_menu.post(e.x_root, e.y_root))
        
        orders_tab = tk.Frame(notebook, bg=COLORS["light"])
        notebook.add(orders_tab, text="📝 Заказы")
        
        order_columns = ("ID", "Пользователь", "Сумма", "Статус", "Дата")
        order_tree = ttk.Treeview(orders_tab, columns=order_columns, 
                                 show="headings", height=20)
        
        for col in order_columns:
            order_tree.heading(col, text=col)
            order_tree.column(col, width=120)
        
        orders = self.db.get_all_orders()
        for order in orders:
            total_rub = usd_to_rub(order[2])
            status_text = {
                'pending': '⏳ В обработке',
                'processing': '🔧 Обрабатывается',
                'shipped': '🚚 Отправлен',
                'delivered': '✅ Доставлен',
                'cancelled': '❌ Отменен'
            }.get(order[3], order[3])
            
            order_tree.insert("", "end", values=(
                order[0], order[7], format_rubles(total_rub), status_text, order[7]
            ))
        
        order_tree.pack(fill="both", expand=True)
        
        status_frame = tk.Frame(orders_tab, bg=COLORS["light"])
        status_frame.pack(fill="x", pady=10)
        
        status_var = tk.StringVar(value="processing")
        statuses = [("В обработке", "pending"), ("Обрабатывается", "processing"), 
                   ("Отправлен", "shipped"), ("Доставлен", "delivered"), 
                   ("Отменен", "cancelled")]
        
        for text, value in statuses:
            tk.Radiobutton(status_frame, text=text, variable=status_var, 
                          value=value, bg=COLORS["light"]).pack(side="left", padx=10)
        
        tk.Button(status_frame, text="Обновить статус", font=FONTS["body"],
                 bg=COLORS["primary"], fg="white",
                 command=lambda: self.update_order_status(order_tree, status_var.get()))\
                 .pack(side="left", padx=10)
    
    def update_order_status(self, tree, status):
        selected = tree.selection()
        if selected:
            order_id = tree.item(selected[0])['values'][0]
            self.db.update_order_status(order_id, status)
            messagebox.showinfo("Успех", "Статус обновлен")
            self.show_admin_panel()
    
    def add_product_dialog(self):
        dialog = AddProductDialog(self.root, self.db)
        dialog.grab_set()
    
    def edit_product_dialog(self, tree):
        selected = tree.selection()
        if selected:
            product_id = tree.item(selected[0])['values'][0]
            product = self.db.get_product(product_id)
            dialog = EditProductDialog(self.root, self.db, product)
            dialog.grab_set()
    
    def delete_product(self, tree):
        selected = tree.selection()
        if selected:
            product_id = tree.item(selected[0])['values'][0]
            if messagebox.askyesno("Подтверждение", "Удалить товар?"):
                self.db.delete_product(product_id)
                messagebox.showinfo("Успех", "Товар удален")
                self.show_admin_panel()
    
    def show_login(self):
        LoginDialog(self.root, self)
    
    def perform_search(self):
        query = self.search_var.get().strip()
        if query:
            self.clear_content()
            
            tk.Label(self.content, text=f"Результаты поиска: '{query}'", 
                    font=FONTS["title"], bg=COLORS["light"], 
                    fg=COLORS["dark"]).pack(pady=(0, 30))
            
            products = self.db.get_products(search=query)
            
            if products:
                self.show_products(products)
            else:
                tk.Label(self.content, text="Ничего не найдено", 
                        font=FONTS["body"], bg=COLORS["light"]).pack(pady=50)
    
    def update_favorites_count(self):
        pass
    
    def login(self, email, password):
        user = self.db.login_user(email, password)
        
        if user:
            self.current_user = user[0]
            self.user_data = user
            self.user_btn.config(text=f"👤 {user[3]}")
            self.update_cart_counter()
            self.create_menu()
            messagebox.showinfo("Успех", f"Добро пожаловать, {user[3]}!")
            self.show_home_page()
            return True
        else:
            messagebox.showerror("Ошибка", "Неверные данные")
            return False
    
    def logout(self):
        self.current_user = None
        self.user_data = None
        self.user_btn.config(text="👤 ВОЙТИ")
        self.cart_btn.config(text="🛒 КОРЗИНА")
        self.create_menu()
        self.show_home_page()
        messagebox.showinfo("Выход", "Вы успешно вышли")

class AddProductDialog(tk.Toplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        
        self.title("Добавить товар")
        self.geometry("500x600")
        self.configure(bg=COLORS["light"])
        
        self.create_widgets()
    
    def create_widgets(self):
        tk.Label(self, text="➕ Добавить товар", font=FONTS["h1"], 
                bg=COLORS["light"]).pack(pady=20)
        
        fields = [
            ("Название:", "name"),
            ("Описание:", "description"),
            ("Цена ($):", "price"),
            ("Категория:", "category"),
            ("Остаток:", "stock"),
            ("Скидка %:", "discount")
        ]
        
        self.entries = {}
        
        for label_text, field_name in fields:
            frame = tk.Frame(self, bg=COLORS["light"])
            frame.pack(fill="x", padx=50, pady=10)
            
            tk.Label(frame, text=label_text, font=FONTS["body"], 
                    bg=COLORS["light"], width=15, anchor="w").pack(side="left")
            
            entry = tk.Entry(frame, font=FONTS["body"], bg=COLORS["white"])
            entry.pack(side="left", fill="x", expand=True)
            
            self.entries[field_name] = entry
        
        self.entries["category"].insert(0, "Телефоны")
        self.entries["price"].insert(0, "100")
        self.entries["stock"].insert(0, "10")
        self.entries["discount"].insert(0, "0")
        
        btn_frame = tk.Frame(self, bg=COLORS["light"])
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame, text="Отмена", font=FONTS["body"], 
                 bg=COLORS["gray"], command=self.destroy).pack(side="left", padx=10)
        
        tk.Button(btn_frame, text="Добавить", font=FONTS["body"], 
                 bg=COLORS["success"], fg="white", 
                 command=self.add_product).pack(side="left", padx=10)
    
    def add_product(self):
        try:
            name = self.entries["name"].get()
            description = self.entries["description"].get()
            price = float(self.entries["price"].get())
            category = self.entries["category"].get()
            stock = int(self.entries["stock"].get())
            discount = int(self.entries["discount"].get())
            
            if not name:
                messagebox.showerror("Ошибка", "Введите название товара")
                return
            
            self.db.add_product(name, description, price, category, stock, discount)
            messagebox.showinfo("Успех", "Товар добавлен")
            self.destroy()
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные данные")

class EditProductDialog(AddProductDialog):
    def __init__(self, parent, db, product):
        super().__init__(parent, db)
        self.title("Редактировать товар")
        self.product = product
        
        self.entries["name"].insert(0, product[1])
        self.entries["description"].insert(0, product[2])
        self.entries["price"].delete(0, tk.END)
        self.entries["price"].insert(0, str(product[3]))
        self.entries["category"].delete(0, tk.END)
        self.entries["category"].insert(0, product[4])
        self.entries["stock"].delete(0, tk.END)
        self.entries["stock"].insert(0, str(product[6]))
        self.entries["discount"].delete(0, tk.END)
        self.entries["discount"].insert(0, str(product[8]))
    
    def add_product(self):
        try:
            name = self.entries["name"].get()
            description = self.entries["description"].get()
            price = float(self.entries["price"].get())
            category = self.entries["category"].get()
            stock = int(self.entries["stock"].get())
            discount = int(self.entries["discount"].get())
            
            if not name:
                messagebox.showerror("Ошибка", "Введите название товара")
                return
            
            self.db.update_product(self.product[0], name, description, 
                                  price, category, stock, discount)
            messagebox.showinfo("Успех", "Товар обновлен")
            self.destroy()
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные данные")

if __name__ == "__main__":
    root = tk.Tk()
    app = FamiliaApp(root)
    root.mainloop()
