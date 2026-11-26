import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# 1. Підключення до БД та створення таблиці
conn = sqlite3.connect("students.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        group_name TEXT NOT NULL,
        avg_grade REAL NOT NULL
    )
""")
conn.commit()

# Функція валідації (перевірки введених значень)
def validate_inputs(name, group, grade_str):
    if not name or not group or not grade_str:
        messagebox.showwarning("Помилка вводу", "Усі поля мають бути заповнені!")
        return None
    try:
        grade = float(grade_str)
        if not (0 <= grade <= 100):
            messagebox.showwarning("Помилка вводу", "Середній бал має бути в межах від 0 до 100!")
            return None
        return grade
    except ValueError:
        messagebox.showwarning("Помилка вводу", "Середній бал має бути числом!")
        return None

# Очищення полів вводу
def clear_entries():
    entry_name.delete(0, tk.END)
    entry_group.delete(0, tk.END)
    entry_grade.delete(0, tk.END)

# READ: Оновлення даних у таблиці GUI
def refresh_table():
    for row in tree.get_children():
        tree.delete(row)
    cursor.execute("SELECT id, full_name, group_name, avg_grade FROM students")
    for record in cursor.fetchall():
        tree.insert("", tk.END, values=record)

# CREATE: Додавання нового студента
def add_student():
    name = entry_name.get().strip()
    group = entry_group.get().strip()
    grade = validate_inputs(name, group, entry_grade.get().strip())
    if grade is None:
        return

    cursor.execute(
        "INSERT INTO students (full_name, group_name, avg_grade) VALUES (?, ?, ?)",
        (name, group, grade)
    )
    conn.commit()
    clear_entries()
    refresh_table()

# Підстановка даних у поля при виборі рядка в таблиці
def on_row_select(event):
    selected = tree.selection()
    if selected:
        values = tree.item(selected[0], "values")
        clear_entries()
        entry_name.insert(0, values[1])
        entry_group.insert(0, values[2])
        entry_grade.insert(0, values[3])

# UPDATE: Редагування обраного студента
def update_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Увага", "Оберіть студента в таблиці для редагування!")
        return

    student_id = tree.item(selected[0], "values")[0]
    name = entry_name.get().strip()
    group = entry_group.get().strip()
    grade = validate_inputs(name, group, entry_grade.get().strip())
    if grade is None:
        return

    cursor.execute(
        "UPDATE students SET full_name = ?, group_name = ?, avg_grade = ? WHERE id = ?",
        (name, group, grade, student_id)
    )
    conn.commit()
    clear_entries()
    refresh_table()

# DELETE: Видалення обраного студента
def delete_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Увага", "Оберіть студента в таблиці для видалення!")
        return

    student_id = tree.item(selected[0], "values")[0]
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    clear_entries()
    refresh_table()

# 2. Побудова графічного інтерфейсу (GUI)
root = tk.Tk()
root.title("Керування списком студентів (CRUD + SQLite)")
root.geometry("600x420")

# Блок полів введення
form_frame = tk.Frame(root, padx=10, pady=10)
form_frame.pack(fill=tk.X)

tk.Label(form_frame, text="ПІБ студента:").grid(row=0, column=0, sticky=tk.W, pady=3)
entry_name = tk.Entry(form_frame, width=35)
entry_name.grid(row=0, column=1, padx=5, pady=3)

tk.Label(form_frame, text="Група:").grid(row=1, column=0, sticky=tk.W, pady=3)
entry_group = tk.Entry(form_frame, width=35)
entry_group.grid(row=1, column=1, padx=5, pady=3)

tk.Label(form_frame, text="Середній бал (0-100):").grid(row=2, column=0, sticky=tk.W, pady=3)
entry_grade = tk.Entry(form_frame, width=35)
entry_grade.grid(row=2, column=1, padx=5, pady=3)

# Блок кнопок керування
btn_frame = tk.Frame(root, pady=5)
btn_frame.pack()

tk.Button(btn_frame, text="Додати (Create)", command=add_student, width=16).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Оновити список (Read)", command=refresh_table, width=18).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Редагувати (Update)", command=update_student, width=18).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="Видалити (Delete)", command=delete_student, width=16).grid(row=0, column=3, padx=5)

# Таблиця для відображення записів (Treeview)
columns = ("id", "full_name", "group_name", "avg_grade")
tree = ttk.Treeview(root, columns=columns, show="headings", height=11)
tree.heading("id", text="ID")
tree.heading("full_name", text="ПІБ студента")
tree.heading("group_name", text="Група")
tree.heading("avg_grade", text="Середній бал")

tree.column("id", width=40, anchor=tk.CENTER)
tree.column("full_name", width=250)
tree.column("group_name", width=120, anchor=tk.CENTER)
tree.column("avg_grade", width=110, anchor=tk.CENTER)

tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
tree.bind("<<TreeviewSelect>>", on_row_select)

# Початкове завантаження даних у таблицю
refresh_table()

root.mainloop()
conn.close()
