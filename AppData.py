import sqlite3
from sqlite3 import Error
import hashlib
from datetime import datetime
from abc import ABC, abstractmethod

# --- Abstraction & Encapsulation ---

class Person:
    """فئة القاعدة (Base Class) لتطبيق مبدأ الوراثة"""
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender

    def get_details(self):
        """دالة سيتم تطبيق تعدد الأشكال (Polymorphism) عليها"""
        return f"Person: {self.name}"

class Employee(Person):
    """فئة الموظف ترث من الشخص (Inheritance)"""
    def __init__(self, emp_id, name, dept, role, gender, status, salary):
        super().__init__(name, gender)
        self.id = emp_id
        self.dept = dept
        self.role = role
        self.status = status
        # Encapsulation: جعل الراتب خاصاً
        self.__salary = salary 

    # Getter للوصول للراتب المحمي
    def get_salary(self):
        return self.__salary

    def get_details(self):
        """تطبيق Polymorphism: تغيير سلوك الدالة عن فئة الأب"""
        return f"Employee: {self.name}, Position: {self.role}"

class DatabaseManager:
    """فئة لإدارة قاعدة البيانات (Abstraction)"""
    def __init__(self, db_name='Employees.db'):
        self.db_name = db_name
        self.create_tables()

    def get_connection(self):
        try:
            return sqlite3.connect(self.db_name)
        except Error as e:
            print(f"Error: {e}")
            return None

    def create_tables(self):
        with self.get_connection() as conn:
            if conn:
                cursor = conn.cursor()
                cursor.execute('''CREATE TABLE IF NOT EXISTS Employees(
                                   id TEXT PRIMARY KEY, name TEXT, dept TEXT, 
                                   role TEXT, gender TEXT, status TEXT, salary REAL)''')
                cursor.execute('''CREATE TABLE IF NOT EXISTS Users(
                                   username TEXT PRIMARY KEY, password TEXT)''')
                # جدول السجلات (Audit Logs)
                cursor.execute('''CREATE TABLE IF NOT EXISTS Logs(
                                   id INTEGER PRIMARY KEY AUTOINCREMENT, 
                                   action TEXT, details TEXT, timestamp TEXT)''')
                
                cursor.execute('SELECT COUNT(*) FROM Users')
                if cursor.fetchone()[0] == 0:
                    hashed_pass = hashlib.sha256('admin123'.encode()).hexdigest()
                    cursor.execute('INSERT INTO Users VALUES (?, ?)', ('admin', hashed_pass))
                conn.commit()

    def fetch_all(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Employees ORDER BY name')
        data = cursor.fetchall()
        conn.close()
        return data

    def insert_employee(self, emp):
        """تستقبل كائن من فئة Employee (OOP Approach)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO Employees VALUES(?,?,?,?,?,?,?)''',
                       (emp.id, emp.name, emp.dept, emp.role, emp.gender, emp.status, emp.get_salary()))
        self.log_action("ADD", f"Added employee {emp.name} (ID: {emp.id})", cursor)
        conn.commit()
        conn.close()

    def delete_employee(self, emp_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM Employees WHERE id=?', (emp_id,))
        self.log_action("DELETE", f"Deleted employee ID: {emp_id}", cursor)
        conn.commit()
        conn.close()

    def update_employee(self, emp):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''UPDATE Employees SET name=?, dept=?, role=?, gender=?, 
                          status=?, salary=? WHERE id=?''',
                       (emp.name, emp.dept, emp.role, emp.gender, emp.status, emp.get_salary(), emp.id))
        self.log_action("UPDATE", f"Updated employee {emp.name} (ID: {emp.id})", cursor)
        conn.commit()
        conn.close()

    def log_action(self, action, details, cursor=None):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if cursor:
            cursor.execute('INSERT INTO Logs (action, details, timestamp) VALUES (?, ?, ?)', 
                           (action, details, now))
        else:
            with self.get_connection() as conn:
                c = conn.cursor()
                c.execute('INSERT INTO Logs (action, details, timestamp) VALUES (?, ?, ?)', 
                               (action, details, now))
                conn.commit()

    def id_exists(self, emp_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM Employees WHERE id=?', (emp_id,))
            return cursor.fetchone()[0] > 0

    def validate_login(self, username, password):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            hashed_pw = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute('SELECT * FROM Users WHERE username=? AND password=?', (username, hashed_pw))
            return cursor.fetchone() is not None

    def get_summary_stats(self):
        """جلب إحصائيات عامة للوحة التحكم"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*), AVG(salary), SUM(salary) FROM Employees')
            res = cursor.fetchone()
            return {
                'total': res[0] or 0,
                'avg_salary': round(res[1] or 0, 2),
                'total_payroll': res[2] or 0
            }

    def get_dept_stats(self):
        """جلب بيانات الموظفين والرواتب مجمعة حسب القسم للرسم البياني"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT dept, COUNT(*), AVG(salary) FROM Employees GROUP BY dept')
            return cursor.fetchall()

    def get_gender_stats(self):
        """جلب بيانات النوع للرسم البياني"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT gender, COUNT(*) FROM Employees GROUP BY gender')
            return cursor.fetchall()

    def get_role_stats(self):
        """جلب عدد الموظفين لكل دور وظيفي للرسم البياني"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT role, COUNT(*) FROM Employees GROUP BY role')
            return cursor.fetchall()