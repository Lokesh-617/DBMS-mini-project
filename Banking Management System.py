import mysql.connector
from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime
import tkinter.font as tkfont

def get_mysql_conn():
    return mysql.connector.connect(
        host='localhost',
        port=3306,
        user='youruser',                  # <-- set your MySQL username here
        password='yourpassword',          # <-- set your MySQL password here
        database='bankdb'                 # <-- must exist in your MySQL server
    )

# --- Database setup ---
conn = get_mysql_conn()
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE,
    password VARCHAR(50)
)
''')
c.execute('''
CREATE TABLE IF NOT EXISTS customers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    account_number VARCHAR(30) UNIQUE,
    balance DOUBLE
)
''')
c.execute('''
CREATE TABLE IF NOT EXISTS transactions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    account_number VARCHAR(30),
    type VARCHAR(20),
    amount DOUBLE,
    timestamp DATETIME
)
''')
c.execute("INSERT IGNORE INTO users (username, password) VALUES (%s, %s)", ('admin', 'admin123'))
conn.commit()
conn.close()

root = Tk()
root.title("🏦 Banking Management System")
root.geometry("950x670")
root.configure(bg="#f7f7fa")

header_font = tkfont.Font(family="Arial", size=26, weight="bold")
ui_font = tkfont.Font(family="Calibri", size=16)
table_font = tkfont.Font(family="Consolas", size=13)
button_font = tkfont.Font(family="Verdana", size=14)

style = ttk.Style()
style.theme_use("clam")
style.configure("Card.TFrame", background="#fff", relief="groove", borderwidth=2)
style.configure("TLabel", font=ui_font, background="#fff", foreground="#4a5777")
style.configure("Header.TLabel", font=header_font, background="#fff", foreground="#373f65", padding=18)
style.configure("Treeview.Heading", font=table_font, background="#e0e4f0", foreground="#35477d")
style.configure("Treeview", font=table_font, rowheight=32, fieldbackground="#f4f5fc", background="#ffffff", foreground="#3e4b66")
style.configure("TButton", font=button_font, padding=10, borderwidth=0, background="#d0dbf0", foreground="#353f56", relief="groove")
style.map("TButton", background=[("active", "#a5b8e6"), ("!active", "#d0dbf0")], foreground=[("active", "#222944"), ("!active", "#353f56")])

def add_btn_hover(btn):
    def on_enter(_): btn.configure(cursor="hand2", relief="ridge", background="#a5b8e6")
    def on_leave(_): btn.configure(cursor="", relief="groove", background="#d0dbf0")
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)

def clear_root():
    for widget in root.winfo_children():
        widget.destroy()

def card_frame(master, padx=40, pady=30):
    return ttk.Frame(master, padding=(padx, pady), style="Card.TFrame")

def enhance_buttons(container):
    for w in container.winfo_children():
        if isinstance(w, ttk.Button): add_btn_hover(w)

def header_banner(text):
    banner = ttk.Frame(root, style="Card.TFrame")
    lbl = ttk.Label(banner, text=text, style="Header.TLabel")
    lbl.pack(fill=X)
    banner.place(relx=0.5, rely=0.08, anchor="n", relwidth=0.96)
    return banner

def login_screen():
    clear_root()
    header_banner("🔐 Bank Login")
    frame = card_frame(root, padx=53, pady=49)
    frame.pack(expand=True)
    ttk.Label(frame, text="Username:").grid(row=1, column=0, sticky=E, pady=18, padx=14)
    username_entry = ttk.Entry(frame, width=32, font=table_font)
    username_entry.grid(row=1, column=1, pady=18)
    ttk.Label(frame, text="Password:").grid(row=2, column=0, sticky=E, pady=18, padx=14)
    password_entry = ttk.Entry(frame, show="*", width=32, font=table_font)
    password_entry.grid(row=2, column=1, pady=18)
    def login():
        user, pwd = username_entry.get().strip(), password_entry.get().strip()
        if not user or not pwd:
            messagebox.showerror("Error", "Please enter username and password")
            return
        conn = get_mysql_conn()
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE username=%s AND password=%s", (user, pwd))
        result = c.fetchone()
        conn.close()
        if result: dashboard()
        else: messagebox.showerror("Error", "Invalid credentials")
    login_btn = ttk.Button(frame, text="Login", command=login)
    login_btn.grid(row=3, column=0, columnspan=2, pady=27)
    enhance_buttons(frame)

def dashboard():
    clear_root()
    header_banner("📋 Dashboard")
    frame = card_frame(root, padx=49, pady=40)
    frame.pack(expand=True)
    btn_add = ttk.Button(frame, text="Add Customer", width=29, command=add_customer)
    btn_view = ttk.Button(frame, text="View Customers", width=29, command=view_customers)
    btn_ops = ttk.Button(frame, text="Deposit / Withdraw", width=29, command=account_operations)
    btn_hist = ttk.Button(frame, text="Transaction History", width=29, command=transaction_history)
    btn_logout = ttk.Button(frame, text="Logout", width=29, command=login_screen)
    btn_add.pack(pady=11)
    btn_view.pack(pady=11)
    btn_ops.pack(pady=11)
    btn_hist.pack(pady=11)
    btn_logout.pack(pady=19)
    enhance_buttons(frame)

def add_customer():
    clear_root()
    header_banner("➕ Add Customer")
    frame = card_frame(root, padx=46, pady=40)
    frame.pack(expand=True)
    ttk.Label(frame, text="Name:").grid(row=1, column=0, sticky=E, padx=13, pady=12)
    name_entry = ttk.Entry(frame, width=32, font=table_font)
    name_entry.grid(row=1, column=1, pady=12)
    ttk.Label(frame, text="Account Number:").grid(row=2, column=0, sticky=E, padx=13, pady=12)
    acc_entry = ttk.Entry(frame, width=32, font=table_font)
    acc_entry.grid(row=2, column=1, pady=12)
    ttk.Label(frame, text="Initial Balance:").grid(row=3, column=0, sticky=E, padx=13, pady=12)
    bal_entry = ttk.Entry(frame, width=32, font=table_font)
    bal_entry.grid(row=3, column=1, pady=12)
    def save_customer():
        name, acc = name_entry.get().strip(), acc_entry.get().strip()
        if not name or not acc:
            messagebox.showerror("Error", "Name and account number are required")
            return
        try: bal = float(bal_entry.get())
        except: messagebox.showerror("Error", "Invalid balance"); return
        conn = get_mysql_conn()
        c = conn.cursor()
        try:
            c.execute("INSERT INTO customers (name, account_number, balance) VALUES (%s, %s, %s)", (name, acc, bal))
            conn.commit()
            messagebox.showinfo("Success", "Customer added")
            dashboard()
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Account number already exists")
        finally: conn.close()
    save_btn = ttk.Button(frame, text="Save", command=save_customer)
    save_btn.grid(row=4, column=0, columnspan=2, pady=17)
    ttk.Button(frame, text="Back", command=dashboard).grid(row=5, column=0, columnspan=2)
    enhance_buttons(frame)

def view_customers():
    clear_root()
    header_banner("👥 Customer List")
    outer = card_frame(root, padx=21, pady=18)
    outer.pack(fill=BOTH, expand=True)
    cols = ("Name", "Account", "Balance")
    table_frame = ttk.Frame(outer)
    table_frame.pack(fill=BOTH, expand=True)
    scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)
    scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
    tree = ttk.Treeview(table_frame, columns=cols, show="headings", yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
    scroll_y.config(command=tree.yview)
    scroll_x.config(command=tree.xview)
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=265 if col != "Balance" else 160, anchor=W)
    scroll_y.pack(side=RIGHT, fill=Y)
    scroll_x.pack(side=BOTTOM, fill=X)
    tree.pack(fill=BOTH, expand=True)
    conn = get_mysql_conn()
    c = conn.cursor()
    c.execute("SELECT name, account_number, balance FROM customers")
    rows = c.fetchall()
    conn.close()
    for row in rows: tree.insert("", END, values=(row[0], row[1], f"₹{row[2]:.2f}"))
    ttk.Button(outer, text="Back", command=dashboard).pack(pady=13)
    enhance_buttons(outer)

def account_operations():
    clear_root()
    header_banner("💰 Account Operation")
    frame = card_frame(root, padx=41, pady=27)
    frame.pack(expand=True)
    ttk.Label(frame, text="Account Number:").grid(row=1, column=0, sticky=E, padx=13, pady=13)
    acc_entry = ttk.Entry(frame, width=32, font=table_font)
    acc_entry.grid(row=1, column=1, pady=13)
    ttk.Label(frame, text="Amount:").grid(row=2, column=0, sticky=E, padx=13, pady=13)
    amt_entry = ttk.Entry(frame, width=32, font=table_font)
    amt_entry.grid(row=2, column=1, pady=13)
    def deposit():
        acc = acc_entry.get().strip()
        try: amt = float(amt_entry.get())
        except: messagebox.showerror("Error", "Invalid amount"); return
        if not acc or amt <= 0:
            messagebox.showerror("Error", "Provide valid account and positive amount")
            return
        conn = get_mysql_conn()
        c = conn.cursor()
        c.execute("SELECT balance FROM customers WHERE account_number=%s", (acc,))
        result = c.fetchone()
        if result:
            new_bal = result[0] + amt
            c.execute("UPDATE customers SET balance=%s WHERE account_number=%s", (new_bal, acc))
            c.execute("INSERT INTO transactions (account_number, type, amount, timestamp) VALUES (%s, %s, %s, %s)", (acc, 'Deposit', amt, datetime.now()))
            conn.commit()
            messagebox.showinfo("Success", "Amount deposited")
        else:
            messagebox.showerror("Error", "Account not found")
        conn.close()
    def withdraw():
        acc = acc_entry.get().strip()
        try: amt = float(amt_entry.get())
        except: messagebox.showerror("Error", "Invalid amount"); return
        if not acc or amt <= 0:
            messagebox.showerror("Error", "Provide valid account and positive amount")
            return
        conn = get_mysql_conn()
        c = conn.cursor()
        c.execute("SELECT balance FROM customers WHERE account_number=%s", (acc,))
        result = c.fetchone()
        if result and result[0] >= amt:
            new_bal = result[0] - amt
            c.execute("UPDATE customers SET balance=%s WHERE account_number=%s", (new_bal, acc))
            c.execute("INSERT INTO transactions (account_number, type, amount, timestamp) VALUES (%s, %s, %s, %s)", (acc, 'Withdraw', amt, datetime.now()))
            conn.commit()
            messagebox.showinfo("Success", "Amount withdrawn")
        else:
            messagebox.showerror("Error", "Insufficient balance or account not found")
        conn.close()
    btn_dep = ttk.Button(frame, text="Deposit", command=deposit)
    btn_wdr = ttk.Button(frame, text="Withdraw", command=withdraw)
    btn_dep.grid(row=3, column=0, pady=17, padx=7)
    btn_wdr.grid(row=3, column=1, pady=17, padx=7)
    ttk.Button(frame, text="Back", command=dashboard).grid(row=4, column=0, columnspan=2)
    enhance_buttons(frame)

def transaction_history():
    clear_root()
    header_banner("📜 Transaction History")
    outer = card_frame(root, padx=20, pady=15)
    outer.pack(fill=BOTH, expand=True)
    filter_frame = ttk.Frame(outer)
    filter_frame.pack(fill=X, pady=11)
    ttk.Label(filter_frame, text="Account Number:").pack(side=LEFT, padx=(1, 12))
    acc_filter = ttk.Entry(filter_frame, width=36, font=table_font)
    acc_filter.pack(side=LEFT, padx=(0, 8))
    cols = ("ID", "Account", "Type", "Amount", "Timestamp")
    table_frame = ttk.Frame(outer)
    table_frame.pack(fill=BOTH, expand=True, pady=8)
    scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)
    scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
    tree = ttk.Treeview(table_frame, columns=cols, show="headings", yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
    scroll_y.config(command=tree.yview)
    scroll_x.config(command=tree.xview)
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=178 if col in ("ID", "Type") else 208, anchor=E if col=="Amount" else W)
    scroll_y.pack(side=RIGHT, fill=Y)
    scroll_x.pack(side=BOTTOM, fill=X)
    tree.pack(fill=BOTH, expand=True)
    def load_transactions(acc_like: str):
        for i in tree.get_children():
            tree.delete(i)
        conn = get_mysql_conn()
        c = conn.cursor()
        if acc_like:
            c.execute("SELECT id, account_number, type, amount, timestamp FROM transactions WHERE account_number LIKE %s ORDER BY id DESC", (f"%{acc_like}%",))
        else:
            c.execute("SELECT id, account_number, type, amount, timestamp FROM transactions ORDER BY id DESC")
        rows = c.fetchall()
        conn.close()
        for r in rows:
            tree.insert("", END, values=(r[0], r[1], r[2], f"₹{r[3]:.2f}", r[4]))
    ttk.Button(filter_frame, text="Search", command=lambda: load_transactions(acc_filter.get().strip())).pack(side=LEFT)
    ttk.Button(filter_frame, text="Show All", command=lambda: load_transactions("")).pack(side=LEFT, padx=13)
    ttk.Button(outer, text="Back", command=dashboard).pack(pady=15)
    load_transactions("")
    enhance_buttons(outer)

login_screen()
root.mainloop()
