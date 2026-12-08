import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from mysql.connector import Error


# ==========================================
# КЛАСС БАЗЫ ДАННЫХ (Стр. 15-16 лекции)
# ==========================================
class Database:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                database='ritual_db',  # Имя вашей БД
                user='root',
                password='1234567890'  # Ваш пароль от MySQL
            )
            if self.connection.is_connected():
                print("Подключение установлено!")
        except Error as e:
            messagebox.showerror("Ошибка подключения", f"Не удалось подключиться к БД:\n{e}")
            self.connection = None

    def execute_query(self, query, params=()):
        if not self.connection or not self.connection.is_connected():
            self.connect()
            if not self.connection:
                return None

        cursor = self.connection.cursor()
        try:
            cursor.execute(query, params)
            if query.strip().upper().startswith(('INSERT', 'UPDATE', 'DELETE')):
                self.connection.commit()
            return cursor
        except Error as e:
            messagebox.showerror("Ошибка запроса", f"Ошибка MySQL: {e}")
            print(f"Ошибка MySQL: {e}")
            return None

    def fetch_all(self, query, params=()):
        cursor = self.execute_query(query, params)
        if cursor:
            return cursor.fetchall()
        return []

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Соединение закрыто")


# ==========================================
# КЛАСС ИНТЕРФЕЙСА (Стр. 18-22 лекции)
# ==========================================
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Информационная система: Ритуальные услуги")
        self.root.geometry("950x600")
        self.db = Database()

        # Переменные для полей ввода
        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.sotr_var = tk.StringVar()  # Изменено с agent_var
        self.date_var = tk.StringVar()  # Изменено с desc_var
        self.selected_id = None

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        # --- Панель ввода ---
        input_frame = tk.Frame(self.root, padx=10, pady=10)
        input_frame.pack(fill=tk.X)

        tk.Label(input_frame, text="ID:").grid(row=0, column=0, sticky="w")
        # ID только для чтения
        tk.Entry(input_frame, textvariable=self.id_var, width=10, state='readonly').grid(row=0, column=1, padx=5,
                                                                                         pady=5)

        tk.Label(input_frame, text="Название:").grid(row=1, column=0, sticky="w")
        tk.Entry(input_frame, textvariable=self.name_var, width=30).grid(row=1, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Цена:").grid(row=2, column=0, sticky="w")
        tk.Entry(input_frame, textvariable=self.price_var, width=30).grid(row=2, column=1, padx=5, pady=5)

        # Изменено "Агент" на "Сотрудник"
        tk.Label(input_frame, text="Сотрудник:").grid(row=0, column=2, sticky="w", padx=10)
        tk.Entry(input_frame, textvariable=self.sotr_var, width=30).grid(row=0, column=3, padx=5, pady=5)

        # Изменено "Описание" на "Дата"
        tk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=1, column=2, sticky="w", padx=10)
        tk.Entry(input_frame, textvariable=self.date_var, width=30).grid(row=1, column=3, padx=5, pady=5)

        # --- Панель кнопок ---
        btn_frame = tk.Frame(self.root, padx=10, pady=5)
        btn_frame.pack(fill=tk.X)

        tk.Button(btn_frame, text="Добавить", bg="#4CAF50", fg="white", command=self.add_record).pack(side=tk.LEFT,
                                                                                                      padx=5)
        tk.Button(btn_frame, text="Редактировать", bg="#2196F3", fg="white", command=self.update_record).pack(
            side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Удалить", bg="#f44336", fg="white", command=self.delete_record).pack(side=tk.LEFT,
                                                                                                        padx=5)
        tk.Button(btn_frame, text="Очистить", command=self.clear_fields).pack(side=tk.LEFT, padx=5)

        # Кнопки по заданию
        tk.Button(btn_frame, text="О программе", command=self.show_about).pack(side=tk.RIGHT, padx=5)
        tk.Button(btn_frame, text="Выход", command=self.exit_app).pack(side=tk.RIGHT, padx=5)

        # --- Панель поиска ---
        search_frame = tk.Frame(self.root, padx=10, pady=5)
        search_frame.pack(fill=tk.X)

        tk.Label(search_frame, text="Поиск по названию/сотруднику:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.load_data(self.search_var.get()))  # Автопоиск при вводе
        tk.Entry(search_frame, textvariable=self.search_var, width=30).pack(side=tk.LEFT, padx=5)

        # --- Таблица (Treeview из лекции) ---
        tree_frame = tk.Frame(self.root, padx=10, pady=10)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        # Изменены названия колонок
        columns = ("id", "name", "price", "sotrudnik", "date")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Название услуги")
        self.tree.heading("price", text="Цена")
        self.tree.heading("sotrudnik", text="Сотрудник")
        self.tree.heading("date", text="Дата")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=200)
        self.tree.column("price", width=100, anchor="center")
        self.tree.column("sotrudnik", width=150)
        self.tree.column("date", width=150, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Событие выбора строки (двойной клик)
        self.tree.bind("<Double-1>", self.on_item_select)

    # --- Логика работы с БД ---
    def load_data(self, search_query=""):
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        if search_query:
            # Изменен поиск (теперь по названию и сотруднику)
            query = "SELECT * FROM services WHERE name LIKE %s OR sotrudnik LIKE %s"
            param = f"%{search_query}%"
            rows = self.db.fetch_all(query, (param, param))
        else:
            query = "SELECT * FROM services"
            rows = self.db.fetch_all(query)

        for row in rows:
            self.tree.insert("", "end", values=row)

    def add_record(self):
        name = self.name_var.get().strip()
        price_str = self.price_var.get().strip()
        sotr = self.sotr_var.get().strip()
        date_val = self.date_var.get().strip()

        if not name or not price_str or not sotr:
            messagebox.showwarning("Внимание", "Заполните название, цену и сотрудника!")
            return

        try:
            price = int(price_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Цена должна быть целым числом!")
            return

        # Обратные кавычки вокруг date нужны, так как это служебное слово SQL
        query = "INSERT INTO services (name, price, sotrudnik, `date`) VALUES (%s, %s, %s, %s)"
        self.db.execute_query(query, (name, price, sotr, date_val))
        messagebox.showinfo("Успех", "Запись добавлена!")
        self.clear_fields()
        self.load_data()

    def update_record(self):
        if self.selected_id is None:
            messagebox.showwarning("Внимание", "Выберите запись для редактирования!")
            return

        name = self.name_var.get().strip()
        price_str = self.price_var.get().strip()
        sotr = self.sotr_var.get().strip()
        date_val = self.date_var.get().strip()

        try:
            price = int(price_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Цена должна быть целым числом!")
            return

        query = "UPDATE services SET name=%s, price=%s, sotrudnik=%s, `date`=%s WHERE id=%s"
        self.db.execute_query(query, (name, price, sotr, date_val, self.selected_id))
        messagebox.showinfo("Успех", "Запись обновлена!")
        self.clear_fields()
        self.load_data()

    def delete_record(self):
        if self.selected_id is None:
            messagebox.showwarning("Внимание", "Выберите запись для удаления!")
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить запись?"):
            query = "DELETE FROM services WHERE id = %s"
            self.db.execute_query(query, (self.selected_id,))
            messagebox.showinfo("Успех", "Запись удалена!")
            self.clear_fields()
            self.load_data()

    def on_item_select(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, 'values')
            self.selected_id = int(values[0])
            self.id_var.set(values[0])
            self.name_var.set(values[1])
            self.price_var.set(values[2])
            self.sotr_var.set(values[3])  # Изменено
            self.date_var.set(values[4])  # Изменено

    def clear_fields(self):
        self.id_var.set("")
        self.name_var.set("")
        self.price_var.set("")
        self.sotr_var.set("")
        self.date_var.set("")
        self.selected_id = None

    def show_about(self):
        messagebox.showinfo("О программе",
                            "Практическая работа №9\nВариант 12: Ритуальные услуги\nВыполнил: [Ваше Имя]")

    def exit_app(self):
        if messagebox.askyesno("Выход", "Вы действительно хотите выйти?"):
            self.db.close()
            self.root.destroy()


# ==========================================
# ЗАПУСК ПРОГРАММЫ (Стр. 22 лекции)
# ==========================================
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    # Обработка закрытия окна крестиком
    root.protocol("WM_DELETE_WINDOW", lambda: (app.db.close(), root.destroy()))
    root.mainloop()