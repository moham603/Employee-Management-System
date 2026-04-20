from tkinter import *
from tkinter import ttk
import tkinter as tk
from tkinter import messagebox, filedialog
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from AppData import DatabaseManager, Employee

db = DatabaseManager()

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title('Login - Employee Management System')
        self.root.geometry('420x550')
        self.root.configure(bg='#1c1c28')
        
        # Colors
        self.bg_color = '#1c1c28'
        self.accent_color = '#00d2ff'
        self.text_color = '#f0f0f0'
        self.entry_bg = '#28283d'

        # UI Elements
        frame = Frame(self.root, bg=self.bg_color)
        frame.place(relx=0.5, rely=0.5, anchor=CENTER)

        Label(frame, text="Welcome Back", font=('Arial', 20, 'bold'), fg=self.accent_color, bg=self.bg_color).pack(pady=(0, 30))

        Label(frame, text="Username", font=('Arial', 10), fg=self.text_color, bg=self.bg_color).pack(anchor='w', padx=5)
        self.user_var = StringVar()
        self.user_entry = Entry(frame, textvariable=self.user_var, bg=self.entry_bg, fg='white', relief=FLAT, width=30, font=('Arial', 11), highlightthickness=1, highlightbackground=self.accent_color)
        self.user_entry.pack(pady=(5, 15), ipady=5)

        Label(frame, text="Password", font=('Arial', 10), fg=self.text_color, bg=self.bg_color).pack(anchor='w', padx=5)
        self.pass_var = StringVar()
        self.pass_entry = Entry(frame, textvariable=self.pass_var, show="*", bg=self.entry_bg, fg='white', relief=FLAT, width=30, font=('Arial', 11), highlightthickness=1, highlightbackground=self.accent_color)
        self.pass_entry.pack(pady=(5, 30), ipady=5)

        btn_login = Button(frame, text="LOGIN", command=self.handle_login, bg=self.accent_color, fg='#1c1c28', font=('Arial', 11, 'bold'), width=25, bd=0, cursor='hand2', activebackground='#00b8e6')
        btn_login.pack(ipady=5)
        

    def handle_login(self):
        username = self.user_var.get()
        password = self.pass_var.get()

        if db.validate_login(username, password):
            self.root.withdraw() # Hide login window
            self.open_main_app()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def open_main_app(self):
        main_root = Toplevel()

        w, h = 1200, 600
        ws, hs = main_root.winfo_screenwidth(), main_root.winfo_screenheight()
        x, y = (ws/2) - (w/2), (hs/2) - (h/2)
        main_root.geometry('%dx%d+%d+%d' % (w, h, x, y))
        EmployeeApp(main_root)

class AnalyticsWindow:
    def __init__(self, parent):
        self.window = Toplevel(parent)
        self.window.title('Visual Insights - Employee Analytics')
        self.window.geometry('1100x650')
        self.window.configure(bg='#121218')
        
        ws, hs = self.window.winfo_screenwidth(), self.window.winfo_screenheight()
        x, y = (ws/2) - (550), (hs/2) - (325)
        self.window.geometry('+%d+%d' % (x, y))

        Label(self.window, text="Visual Analytics Dashboard", font=('Arial', 22, 'bold'), 
              fg='#00d2ff', bg='#121218').pack(pady=25)

        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        self.fig = None
        self.display_charts()

    def display_charts(self):
        dept_data = db.get_dept_stats()
        gender_data = db.get_gender_stats()
        role_data = db.get_role_stats()

        if not dept_data:
            Label(self.window, text="No data available to generate charts. Add some employees first!", 
                  font=('Arial', 14), fg='#ff5e78', bg='#121218').pack(expand=True)
            return

        self.fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8), facecolor='#121218')
        plt.subplots_adjust(wspace=0.4, hspace=0.5, bottom=0.1, top=0.9)

      
        depts = [row[0] if row[0] else "N/A" for row in dept_data]
        counts = [row[1] for row in dept_data]
        colors = ['#00d2ff', '#00f2a1', '#ff5e78', '#ffcc00', '#a29bfe']
        ax1.pie(counts, labels=depts, autopct='%1.1f%%', startangle=140, 
                colors=colors, textprops={'color': 'white', 'fontsize': 9})
        ax1.set_title("Employees per Dept", color='#00d2ff', fontsize=12, fontweight='bold')

       
        avg_salaries = [row[2] for row in dept_data]
        ax2.bar(depts, avg_salaries, color='#00f2a1', alpha=0.7)
        ax2.set_title("Avg Salary by Dept ($)", color='#00f2a1', fontsize=12, fontweight='bold')
        ax2.set_facecolor('#1c1c28')
        ax2.tick_params(axis='x', colors='white', rotation=20, labelsize=8)
        ax2.tick_params(axis='y', colors='white', labelsize=8)

        
        genders = [row[0] for row in gender_data]
        g_counts = [row[1] for row in gender_data]
        ax3.pie(g_counts, labels=genders, autopct='%1.1f%%', startangle=140, 
                colors=['#4A90E2', '#ff5e78'], textprops={'color': 'white', 'fontsize': 9})
        ax3.set_title("Gender Distribution", color='#4A90E2', fontsize=12, fontweight='bold')

       
        roles = [row[0] if row[0] else "N/A" for row in role_data]
        r_counts = [row[1] for row in role_data]
        ax4.bar(roles, r_counts, color='#ffcc00', alpha=0.7)
        ax4.set_title("Employees per Role", color='#ffcc00', fontsize=12, fontweight='bold')
        ax4.set_facecolor('#1c1c28')
        ax4.tick_params(axis='x', colors='white', rotation=20, labelsize=8)
        ax4.tick_params(axis='y', colors='white', labelsize=8)

        canvas = FigureCanvasTkAgg(self.fig, master=self.window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=BOTH, expand=True, padx=20, pady=10)

    def on_close(self):
        if self.fig:
            plt.close(self.fig)
        self.window.destroy()

class EmployeeApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Employee Management System')
        self.root.geometry('1300x680')
        self.root.configure(bg='#121218')
        
        # Colors & Fonts
        self.bg_color = '#121218'
        self.sidebar_bg = '#1c1c28'
        self.card_bg = '#252538'
        self.text_color = '#e1e1e1'
        self.accent_color = '#00d2ff'
        self.success_color = '#00f2a1'
        self.danger_color = '#ff5e78'
        self.warning_color = '#ffcc00'
        self.row_even = '#1c1c28'
        self.row_odd = '#252538'

        self.font_label = ('Arial', 11, 'bold')
        self.font_entry = ('Segoe UI', 10)
        self.font_title = ('Arial', 16, 'bold')
        self.font_stat = ('Segoe UI', 18, 'bold')

        self.init_vars()
        self.setup_ui()
        self.refresh_table()

    def init_vars(self):
        self.id_var = StringVar()
        self.name_var = StringVar()
        self.dept_var = StringVar()
        self.role_var = StringVar()
        self.gender_var = StringVar(value="Male")
        self.status_var = StringVar()
        self.salary_var = DoubleVar()
        self.search_var = StringVar()

    def setup_ui(self):
        # Main Container
        main_frame = Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)

        # Sidebar (Form)
        left_frame = Frame(main_frame, bg=self.sidebar_bg, padx=20, pady=20, highlightthickness=1, highlightbackground='#3D3D5C')
        left_frame.pack(side=LEFT, fill=Y, padx=(0, 20))

        Label(left_frame, text="MANAGEMENT", font=self.font_title, fg=self.accent_color, bg=self.sidebar_bg).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        fields = [("ID:", self.id_var), ("Name:", self.name_var), ("Dept:", self.dept_var),
                  ("Role:", self.role_var), ("Gender:", self.gender_var), ("Status:", self.status_var), ("Salary:", self.salary_var)]

        for i, (txt, var) in enumerate(fields):
            Label(left_frame, text=txt, font=self.font_label, fg=self.text_color, bg=self.sidebar_bg).grid(row=i+1, column=0, sticky='w', pady=5)
            if txt == "Gender:":
                cb = ttk.Combobox(left_frame, textvariable=var, values=['Male', 'Female'], state='readonly', width=27, font=self.font_entry)
                cb.grid(row=i+1, column=1, padx=10)
            elif txt == "Dept:":
                cb = ttk.Combobox(left_frame, textvariable=var, values=['IT', 'HR', 'Finance', 'Sales', 'Admin'], state='readonly', width=27, font=self.font_entry)
                cb.grid(row=i+1, column=1, padx=10)
            elif txt == "Role:":
                cb = ttk.Combobox(left_frame, textvariable=var, values=['Manager', 'Developer', 'Designer', 'Accountant', 'Intern'], state='readonly', width=27, font=self.font_entry)
                cb.grid(row=i+1, column=1, padx=10)
            elif txt == "Status:":
                cb = ttk.Combobox(left_frame, textvariable=var, values=['Active', 'On Leave', 'Resigned', 'Probation'], state='readonly', width=27, font=self.font_entry)
                cb.grid(row=i+1, column=1, padx=10)
            else:
                Entry(left_frame, textvariable=var, bg='#121218', fg='white', insertbackground='white',
                      relief=FLAT, width=30, font=self.font_entry, highlightthickness=1, highlightbackground='#4A90E2').grid(row=i+1, column=1, padx=10, pady=5)

        # Buttons
        btn_frame = Frame(left_frame, bg=self.sidebar_bg)
        btn_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=20)

        self.create_btn(btn_frame, "➕ Add", self.insert_data, self.success_color, fg_color='#121218').grid(row=0, column=0, padx=5, pady=5)
        self.create_btn(btn_frame, "✏️ Update", self.update_data, self.warning_color).grid(row=0, column=1, padx=5, pady=5)
        self.create_btn(btn_frame, "🗑️ Delete", self.delete_data, self.danger_color).grid(row=1, column=0, padx=5, pady=5)
        self.create_btn(btn_frame, "🔄 Clear", self.clear_form, '#555577').grid(row=1, column=1, padx=5, pady=5)
        self.create_btn(btn_frame, "📊 Export", self.export_to_excel, '#007BFF').grid(row=2, column=0, padx=5, pady=15)
        self.create_btn(btn_frame, "📈 Analytics", self.show_analytics, '#6f42c1').grid(row=2, column=1, padx=5, pady=15)

        # Right Side (Dashboard + Table)
        right_frame = Frame(main_frame, bg=self.bg_color)
        right_frame.pack(side=RIGHT, fill=BOTH, expand=True)

        # Define Columns First
        cols = ('ID', 'Name', 'Dept', 'Role', 'Gender', 'Status', 'Salary')

        # Dashboard Cards
        self.dash_frame = Frame(right_frame, bg=self.bg_color)
        self.dash_frame.pack(fill=X, pady=(0, 10))
        self.total_card = self.create_card(self.dash_frame, "Total Employees", "0", 0)
        self.avg_card = self.create_card(self.dash_frame, "Avg Salary", "$0", 1)
        self.payroll_card = self.create_card(self.dash_frame, "Total Payroll", "$0", 2)

        # Search Bar
        search_frame = Frame(right_frame, bg=self.bg_color, pady=10)
        search_frame.pack(fill=X)
        
        Label(search_frame, text="🔍 Search:", font=self.font_label, fg=self.text_color, bg=self.bg_color).pack(side=LEFT, padx=5)
        self.search_var.trace('w', lambda *args: self.search_data())
        Entry(search_frame, textvariable=self.search_var, bg='#2D2D44', fg='white', 
              relief=FLAT, width=40, font=self.font_entry, highlightthickness=1, highlightbackground='#4A90E2').pack(side=LEFT, padx=10)

        # Treeview Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background=self.row_even, foreground="white", fieldbackground=self.row_even, rowheight=35, font=('Arial', 10), borderwidth=0)
        style.configure("Treeview.Heading", background=self.accent_color, foreground="white", font=('Arial', 11, 'bold'))
        style.map("Treeview", background=[('selected', '#3d3d5c')], foreground=[('selected', self.accent_color)])
        
        # Initialize Treeview
        self.tree = ttk.Treeview(right_frame, columns=cols, show='headings')
        self.tree.tag_configure('oddrow', background=self.row_odd)
        self.tree.tag_configure('evenrow', background=self.row_even)

        column_widths = {
            'ID': 70, 
            'Name': 180, 
            'Dept': 120, 
            'Role': 140, 
            'Gender': 80, 
            'Status': 100, 
            'Salary': 100
        }
        
        for col in cols:
            self.tree.heading(col, text=col, command=lambda _col=col: self.sort_column(_col, False))
            self.tree.column(col, anchor=CENTER, width=column_widths.get(col, 100), stretch=True)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        self.tree.bind('<ButtonRelease-1>', self.get_selected_row)

        sb = ttk.Scrollbar(right_frame, orient=VERTICAL, command=self.tree.yview)
        sb.pack(side=RIGHT, fill=Y)
        self.tree.config(yscrollcommand=sb.set)

    def create_card(self, parent, title, value, col):
        card = Frame(parent, bg=self.card_bg, padx=20, pady=15, highlightthickness=1, highlightbackground='#3D3D5C')
        card.grid(row=0, column=col, padx=10, sticky='nsew')
        parent.grid_columnconfigure(col, weight=1)
        Label(card, text=title, font=('Arial', 10), fg='#A0A0B8', bg=self.card_bg).pack(anchor='w')
        val_lbl = Label(card, text=value, font=self.font_stat, fg='white', bg=self.card_bg)
        val_lbl.pack(anchor='w')
        return val_lbl

    def create_btn(self, parent, text, cmd, color, fg_color='white'):
        return Button(parent, text=text, command=cmd, bg=color, fg=fg_color, font=('Arial', 10, 'bold'),
                      width=12, height=1, cursor='hand2', bd=0, activebackground=color)

    def sort_column(self, col, reverse):
        """إضافة ميزة ترتيب الجدول عند الضغط على العنوان"""
        l = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        
        try:
            l.sort(key=lambda t: float(t[0]), reverse=reverse)
        except ValueError:
            l.sort(reverse=reverse)

        for index, (val, k) in enumerate(l):
            self.tree.move(k, '', index)
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            self.tree.item(k, tags=(tag,))

        self.tree.heading(col, command=lambda: self.sort_column(col, not reverse))

    def refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(db.fetch_all()):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tree.insert('', END, values=row, tags=(tag,))
        self.update_dashboard()

    def update_dashboard(self):
        stats = db.get_summary_stats()
        self.total_card.config(text=str(stats['total']))
        self.avg_card.config(text=f"${stats['avg_salary']:,.0f}")
        self.payroll_card.config(text=f"${stats['total_payroll']:,.0f}")

    def show_analytics(self):
        AnalyticsWindow(self.root)

    def clear_form(self):
        self.id_var.set("")
        self.name_var.set("")
        self.dept_var.set("")
        self.role_var.set("")
        self.gender_var.set("Male")
        self.status_var.set("")
        self.salary_var.set(0.0)
        self.tree.selection_remove(self.tree.focus())

    def get_selected_row(self, event):
        curr = self.tree.focus()
        if curr:
            data = self.tree.item(curr)['values']
            self.id_var.set(data[0])
            self.name_var.set(data[1])
            self.dept_var.set(data[2])
            self.role_var.set(data[3])
            self.gender_var.set(data[4])
            self.status_var.set(data[5])
            try: self.salary_var.set(float(data[6]))
            except: self.salary_var.set(0.0)

    def insert_data(self):
        if not self.id_var.get() or not self.name_var.get():
            messagebox.showwarning("Warning", "ID and Name are required!")
            return
        if db.id_exists(self.id_var.get()):
            messagebox.showerror("Error", "ID already exists!")
            return
        
        try:
            salary = self.salary_var.get()
            if salary < 0: raise ValueError
        except:
            messagebox.showerror("Error", "Please enter a valid positive number for salary")
            return
            
        new_emp = Employee(self.id_var.get(), self.name_var.get(), self.dept_var.get(), 
                           self.role_var.get(), self.gender_var.get(), self.status_var.get(), salary)
        db.insert_employee(new_emp)
        self.refresh_table()
        self.clear_form()
        messagebox.showinfo("Success", "Employee added successfully")

    def update_data(self):
        if not self.tree.focus():
            messagebox.showwarning("Warning", "Select an employee first!")
            return
        
        try:
            salary = self.salary_var.get()
            if salary < 0: raise ValueError
        except:
            messagebox.showerror("Error", "Please enter a valid positive number for salary")
            return

        updated_emp = Employee(self.id_var.get(), self.name_var.get(), self.dept_var.get(), 
                               self.role_var.get(), self.gender_var.get(), self.status_var.get(), salary)
        db.update_employee(updated_emp)
        self.refresh_table()
        messagebox.showinfo("Success", "Data updated successfully")

    def delete_data(self):
        if not self.tree.focus():
            messagebox.showwarning("Warning", "Select an employee first!")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this?"):
            db.delete_employee(self.id_var.get())
            self.refresh_table()
            self.clear_form()

    def search_data(self):
        val = self.search_var.get().lower()
        self.tree.delete(*self.tree.get_children())
        
        display_count = 0
        for row in db.fetch_all():
            if any(val in str(item).lower() for item in row):
                tag = 'evenrow' if display_count % 2 == 0 else 'oddrow'
                self.tree.insert('', END, values=row, tags=(tag,))
                display_count += 1

    def export_to_excel(self):
        data = db.fetch_all()
        if not data:
            messagebox.showwarning("Warning", "No data found to export!")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                 filetypes=[("Excel files", "*.xlsx")],
                                                 title="Save Employee Data")
        if file_path:
            try:
                # تحويل البيانات إلى DataFrame وتسمية الأعمدة
                cols = ['ID', 'Name', 'Department', 'Role', 'Gender', 'Status', 'Salary']
                df = pd.DataFrame(data, columns=cols)
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Success", f"Data exported successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    # Center Login Window
    w, h = 400, 500
    ws, hs = root.winfo_screenwidth(), root.winfo_screenheight()
    x, y = (ws/2) - (w/2), (hs/2) - (h/2)
    root.geometry('%dx%d+%d+%d' % (w, h, x, y))
    
    app = LoginWindow(root)
    root.mainloop()