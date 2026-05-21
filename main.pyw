
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk, ImageEnhance
from datetime import datetime
import sqlite3
import os

class HotelSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Hotel Management System - Final ERP v3.0 (SQL)")
        self.root.state('zoomed')
        
        # --- STEP 1: DATABASE CONNECTION & TABLES ---
        self.init_db()
        
        # Temporary runtime lists for Dashboard tables
        self.recent_checkins = []
        self.recent_checkouts = []
        self.active_bookings = {} # In-memory sync for current session
        
        # Load workers for dropdowns
        self.update_staff_list()
        
        self.show_login_page()

    def init_db(self):
        self.conn = sqlite3.connect("hotel_pro.db")
        self.cur = self.conn.cursor()
        # Rooms Table
        self.cur.execute("CREATE TABLE IF NOT EXISTS rooms (rn TEXT PRIMARY KEY, type TEXT, bed TEXT, price INTEGER, status TEXT, staff TEXT)")
        # Employee Table
        self.cur.execute("CREATE TABLE IF NOT EXISTS employees (id TEXT PRIMARY KEY, name TEXT, role TEXT, salary INTEGER, addr TEXT, acc TEXT, due INTEGER)")
        # Sales Table (Lifetime History)
        self.cur.execute("CREATE TABLE IF NOT EXISTS sales (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, name TEXT, contact TEXT, room TEXT, bill INTEGER)")
        # Payment/Transaction History
        self.cur.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, ref TEXT, name TEXT, amt TEXT)")
        self.conn.commit()

    def update_staff_list(self):
        self.cur.execute("SELECT name FROM employees")
        self.workers = [row[0] for row in self.cur.fetchall()]
        self.workers.append("None")

    # ================= LOGIN SECTION (UNCHANGED FLOW) =================
    def show_login_page(self):
        for widget in self.root.winfo_children(): widget.destroy()
        self.bg_label = tk.Label(self.root); self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.root.bind('<Configure>', self.resize_bg)
        
        self.main_panel = tk.Frame(self.root, bg="white"); self.main_panel.place(relx=0.5, rely=0.5, anchor="center", width=800, height=450)
        left_f = tk.Frame(self.main_panel, bg="white"); left_f.place(relx=0.05, rely=0.1, relwidth=0.45, relheight=0.8)
        tk.Label(left_f, text="LOGIN", font=("Impact", 40), bg="white", fg="#2c3e50").pack(pady=20)
        
        self.user_entry = tk.Entry(left_f, font=("Arial", 16), bg="#f1f2f6", bd=0)
        self.user_entry.pack(pady=10, fill="x", ipady=8); self.user_entry.focus()
        self.pass_entry = tk.Entry(left_f, font=("Arial", 16), bg="#f1f2f6", bd=0, show="*")
        self.pass_entry.pack(pady=10, fill="x", ipady=8)
        
        tk.Button(left_f, text="LOGIN", bg="#0984e3", fg="white", font=("Arial", 14, "bold"), command=self.check_login).pack(pady=20, fill="x", ipady=10)
        self.root.bind('<Return>', lambda event: self.check_login())
        
        right_f = tk.Frame(self.main_panel, bg="white"); right_f.place(relx=0.55, rely=0.1, relwidth=0.4, relheight=0.8)
        try:
            logo_img = Image.open(r"E:\BCA PROJECTS\NEW HOTEL\hotel logo.jpg").resize((280, 280), Image.Resampling.LANCZOS)
            self.logo_p = ImageTk.PhotoImage(logo_img); tk.Label(right_f, image=self.logo_p, bg="white").pack(expand=True)
        except: tk.Label(right_f, text="LOGO", font=("Arial", 30), bg="white").pack(expand=True)

    def resize_bg(self, event):
        try:
            img = Image.open(r"E:\BCA PROJECTS\NEW HOTEL\hotel bg.jpg").resize((event.width, event.height), Image.Resampling.LANCZOS)
            self.bg_photo_resized = ImageTk.PhotoImage(ImageEnhance.Brightness(img).enhance(0.4)); self.bg_label.config(image=self.bg_photo_resized)
        except: pass

    def check_login(self):
        if self.user_entry.get() == "ayush" and self.pass_entry.get() == "123": 
            self.root.unbind('<Return>')
            self.open_dashboard()
        else: messagebox.showerror("Error", "Invalid Details!")

    # ================= SIDEBAR (RESTORED) =================
    def open_dashboard(self):
        for widget in self.root.winfo_children(): widget.destroy()
        self.root.unbind('<Configure>'); self.root.config(bg="#f4f7f6")
        self.sidebar = tk.Frame(self.root, bg="#2c3e50", width=260); self.sidebar.pack(side="left", fill="y"); self.sidebar.pack_propagate(False)
        
        self.prof_f = tk.Frame(self.sidebar, bg="#2c3e50"); self.prof_f.pack(pady=15, fill="x")
        try:
            p_img = Image.open(r"E:\BCA PROJECTS\NEW HOTEL\profilephoto.jpg").resize((130, 160), Image.Resampling.LANCZOS)
            self.p_photo = ImageTk.PhotoImage(p_img); tk.Label(self.prof_f, image=self.p_photo, bg="#2c3e50").pack()
        except: tk.Label(self.prof_f, text="PHOTO", bg="#34495e", fg="white", width=15, height=6).pack()
        tk.Label(self.prof_f, text="Ayush Chaudhary \n(Manager)", font=("Arial", 12, "bold"), fg="white", bg="#2c3e50").pack(pady=5)
        
        self.menu_f = tk.Frame(self.sidebar, bg="#2c3e50"); self.menu_f.pack(fill="x", pady=10)
        self.m_btns = {}
        items = [("📊 Dashboard", "dash"), ("🛒 Sales (Booking)", "sales"), ("💳 Room Payments", "c_pay"), 
                 ("🛏️Manage Rooms", "rooms"), ("👥 Employees", "emp"), ("💰 Staff Salary", "sal"), ("📜 History", "hist")]
        for text, tag in items:
            btn = tk.Button(self.menu_f, text=text, font=("Arial", 11), fg="white", bg="#2c3e50", bd=0, pady=10, anchor="w", padx=25, command=lambda t=tag: self.switch_page(t))
            btn.pack(fill="x"); self.m_btns[tag] = btn
        
        tk.Button(self.sidebar, text="🚪 Logout", font=("Arial", 11, "bold"), fg="#e74c3c", bg="#2c3e50", bd=0, pady=15, command=self.show_login_page).pack(side="bottom", fill="x", pady=20)
        self.content = tk.Frame(self.root, bg="#f4f7f6"); self.content.pack(side="right", fill="both", expand=True)
        self.switch_page("dash")

    def switch_page(self, tag):
        for t, b in self.m_btns.items(): b.config(bg="#2c3e50")
        self.m_btns[tag].config(bg="#3498db")
        for widget in self.content.winfo_children(): widget.destroy()
        if tag == "dash": self.show_dash()
        elif tag == "sales": self.show_sales()
        elif tag == "c_pay": self.show_c_pay()
        elif tag == "rooms": self.show_rooms()
        elif tag == "emp": self.show_emp()
        elif tag == "sal": self.show_sal()
        elif tag == "hist": self.show_hist()

    # ================= DASHBOARD (SQL LOAD) =================
    def create_card(self, parent, title, value, color, col):
        # Yeh function cards banane ke liye zaroori hai
        card = tk.Frame(parent, bg="white", width=210, height=90); card.grid(row=0, column=col, padx=10); card.pack_propagate(False)
        tk.Frame(card, bg=color, height=4).pack(fill="x")
        tk.Label(card, text=title, font=("Arial", 9), bg="white").pack(pady=(10,0))
        tk.Label(card, text=value, font=("Arial", 14, "bold"), bg="white", fg=color).pack()

    def show_dash(self):
        # Dashboard saaf karke naya load karne ke liye
        for widget in self.content.winfo_children():
            widget.destroy()

        header = tk.Frame(self.content, bg="white", height=60); header.pack(fill="x")
        tk.Label(header, text="Overview Dashboard", font=("Arial", 16, "bold"), bg="white").pack(side="left", padx=20)
        
        cont = tk.Frame(self.content, bg="#f4f7f6", padx=20, pady=10); cont.pack(fill="both", expand=True)

        try:
            # 1. SQL Calculations for Cards
            self.cur.execute("SELECT COUNT(*) FROM rooms")
            total_r = self.cur.fetchone()[0]
            self.cur.execute("SELECT COUNT(*) FROM rooms WHERE status='Occupied'")
            occ_r = self.cur.fetchone()[0]
            self.cur.execute("SELECT COUNT(*), SUM(due) FROM employees")
            e_data = self.cur.fetchone()

            # Cards Section
            cards_f = tk.Frame(cont, bg="#f4f7f6"); cards_f.pack(fill="x", pady=10)
            self.create_card(cards_f, "Total Rooms", str(total_r), "#3498db", 0)
            self.create_card(cards_f, "Occupied Rooms", str(occ_r), "#e67e22", 1)
            self.create_card(cards_f, "Active Staff", str(e_data[0]), "#2ecc71", 2)
            self.create_card(cards_f, "Pending Salary", f"₹{e_data[1] or 0}", "#e74c3c", 3)
            
            t_row = tk.Frame(cont, bg="#f4f7f6"); t_row.pack(fill="both", expand=True)

            # --- Table 1: Recent Check-ins ---
            f1 = tk.LabelFrame(t_row, text="Recent Check-ins", bg="white"); f1.pack(side="left", fill="both", expand=True, padx=5)
            self.t1 = ttk.Treeview(f1, columns=("r","g","d"), show="headings", height=8)
            self.t1.heading("r", text="Room"); self.t1.heading("g", text="Guest"); self.t1.heading("d", text="Date")
            self.t1.column("r", width=40); self.t1.column("g", width=100); self.t1.column("d", width=100)
            self.t1.pack(fill="both", expand=True)
            
            try:
                self.cur.execute("SELECT room, name, date FROM sales ORDER BY id DESC LIMIT 5")
                for d in self.cur.fetchall(): self.t1.insert('', 'end', values=d)
            except:
                self.cur.execute("SELECT room, name FROM sales ORDER BY id DESC LIMIT 5")
                for d in self.cur.fetchall(): self.t1.insert('', 'end', values=(d[0], d[1], "N/A"))

            # --- Table 2: Recent Check-outs ---
            f2 = tk.LabelFrame(t_row, text="Recent Check-outs", bg="white"); f2.pack(side="left", fill="both", expand=True, padx=5)
            self.t2 = ttk.Treeview(f2, columns=("r","g","d"), show="headings", height=8)
            self.t2.heading("r", text="Room"); self.t2.heading("g", text="Guest"); self.t2.heading("d", text="Date")
            self.t2.column("r", width=40); self.t2.column("g", width=100); self.t2.column("d", width=100)
            self.t2.pack(fill="both", expand=True)

            try:
                self.cur.execute("SELECT ref, name, date FROM history WHERE ref LIKE 'Room%' ORDER BY id DESC LIMIT 5")
                for d in self.cur.fetchall(): 
                    self.t2.insert('', 'end', values=(d[0].replace("Room ", ""), d[1], d[2]))
            except:
                self.cur.execute("SELECT ref, name FROM history WHERE ref LIKE 'Room%' ORDER BY id DESC LIMIT 5")
                for d in self.cur.fetchall(): 
                    self.t2.insert('', 'end', values=(d[0].replace("Room ", ""), d[1], "N/A"))

            # --- Table 3: Staff ---
            f3 = tk.LabelFrame(t_row, text="Staff Assignment", bg="white"); f3.pack(side="left", fill="both", expand=True, padx=5)
            self.t3 = ttk.Treeview(f3, columns=("n","s"), show="headings", height=8)
            self.t3.heading("n", text="Staff"); self.t3.heading("s", text="Room"); self.t3.pack(fill="both", expand=True)
            self.cur.execute("SELECT staff, rn FROM rooms LIMIT 5")
            for r in self.cur.fetchall(): self.t3.insert('', 'end', values=r)

        except Exception as main_e:
            tk.Label(cont, text=f"Critical Error: {main_e}", fg="red").pack()

    # ================= MANAGE ROOMS (SQL) =================
    def show_rooms(self):
        main_f = tk.Frame(self.content, bg="#f4f7f6", padx=20, pady=20); main_f.pack(fill="both", expand=True)
        form = tk.Frame(main_f, bg="white", padx=15, pady=15, width=320); form.pack(side="left", fill="y", padx=(0,20))
        self.rn, self.rp = tk.StringVar(), tk.StringVar()
        for l, v in [("Room No", self.rn), ("Price", self.rp)]:
            tk.Label(form, text=l, bg="white").pack(anchor="w")
            tk.Entry(form, textvariable=v, bg="#f1f2f6", bd=0).pack(fill="x", pady=5, ipady=4)
        tk.Label(form, text="Type", bg="white").pack(anchor="w")
        self.rt = ttk.Combobox(form, values=["AC", "Non-AC"], state="readonly"); self.rt.pack(fill="x", pady=5)
        tk.Label(form, text="Bed", bg="white").pack(anchor="w")
        self.rb = ttk.Combobox(form, values=["Single", "Double", "Luxury"], state="readonly"); self.rb.pack(fill="x", pady=5)
        tk.Label(form, text="Staff", bg="white").pack(anchor="w")
        self.rs = ttk.Combobox(form, values=self.workers, state="readonly"); self.rs.pack(fill="x", pady=5)
        
        tk.Button(form, text="ADD ROOM", bg="#2ecc71", fg="white", font=("Arial", 10, "bold"), command=self.add_room).pack(fill="x", pady=10, ipady=6)
        tk.Button(form, text="DELETE SELECTED", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), command=self.del_room).pack(fill="x", ipady=6)

        t_f = tk.Frame(main_f, bg="white", padx=10, pady=10); t_f.pack(side="right", fill="both", expand=True)
        self.r_tab = ttk.Treeview(t_f, columns=("n","t","b","p","s","st"), show="headings")
        for c,h in [("n","No"),("t","Type"),("b","Bed"),("p","Price"),("s","Status"),("st","Staff")]: self.r_tab.heading(c,text=h); self.r_tab.column(c, width=70)
        self.r_tab.pack(fill="both", expand=True)
        self.cur.execute("SELECT * FROM rooms")
        for r in self.cur.fetchall(): self.r_tab.insert('', 'end', values=r)

    def add_room(self):
        try:
            self.cur.execute("INSERT INTO rooms VALUES (?,?,?,?,?,?)", (self.rn.get(), self.rt.get(), self.rb.get(), int(self.rp.get() or 0), "Available", self.rs.get()))
            self.conn.commit()
            self.switch_page("rooms")
        except: messagebox.showerror("Error", "Room No duplicate hai ya invalid data!")
    
    def del_room(self):
        sel = self.r_tab.selection()
        if sel:
            v = self.r_tab.item(sel[0])['values'][0]
            self.cur.execute("DELETE FROM rooms WHERE rn=?", (str(v),))
            self.conn.commit()
            self.switch_page("rooms")

    # ================= EMPLOYEES (SQL) =================
    def show_emp(self):
        main_f = tk.Frame(self.content, bg="#f4f7f6", padx=20, pady=20); main_f.pack(fill="both", expand=True)
        form = tk.Frame(main_f, bg="white", padx=15, pady=15, width=320); form.pack(side="left", fill="y", padx=(0,20))
        self.ei, self.en, self.es, self.ea, self.el = tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar()
        for l, v in [("ID", self.ei), ("Name", self.en), ("Salary", self.es), ("Account", self.ea), ("Address", self.el)]:
            tk.Label(form, text=l, bg="white").pack(anchor="w")
            tk.Entry(form, textvariable=v, bg="#f1f2f6", bd=0).pack(fill="x", pady=2, ipady=4)
        
        tk.Button(form, text="SAVE EMPLOYEE", bg="#3498db", fg="white", font=("Arial", 10, "bold"), command=self.add_emp).pack(fill="x", pady=10, ipady=6)
        tk.Button(form, text="DELETE EMPLOYEE", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), command=self.del_emp).pack(fill="x", ipady=6)

        t_f = tk.Frame(main_f, bg="white", padx=10, pady=10); t_f.pack(side="right", fill="both", expand=True)
        self.e_tab = ttk.Treeview(t_f, columns=("i","n","s","a"), show="headings")
        for c,h in [("i","ID"),("n","Name"),("s","Salary"),("a","Account")]: self.e_tab.heading(c,text=h); self.e_tab.column(c, width=100)
        self.e_tab.pack(fill="both", expand=True)
        self.cur.execute("SELECT id, name, salary, acc FROM employees")
        for e in self.cur.fetchall(): self.e_tab.insert('', 'end', values=e)

    def add_emp(self):
        try:
            self.cur.execute("INSERT INTO employees VALUES (?,?,?,?,?,?,?)", (self.ei.get(), self.en.get(), "Staff", int(self.es.get() or 0), self.el.get(), self.ea.get(), int(self.es.get() or 0)))
            self.conn.commit(); self.update_staff_list()
            self.switch_page("emp")
        except: messagebox.showerror("Error", "Duplicate ID!")

    def del_emp(self):
        sel = self.e_tab.selection()
        if sel:
            v = self.e_tab.item(sel[0])['values'][0]
            self.cur.execute("DELETE FROM employees WHERE id=?", (str(v),))
            self.conn.commit(); self.update_staff_list()
            self.switch_page("emp")

    # ================= SALES & HISTORY (SQL) =================
    def show_sales(self):
        main_f = tk.Frame(self.content, bg="#f4f7f6", padx=20, pady=10); main_f.pack(fill="both", expand=True)
        f = tk.Frame(main_f, bg="white", padx=15, pady=15, width=350); f.pack(side="left", fill="y", padx=(0,15))
        self.cn, self.cc, self.cd = tk.StringVar(), tk.StringVar(), tk.StringVar()
        for l, v in [("Guest Name", self.cn), ("Contact", self.cc), ("Days", self.cd)]:
            tk.Label(f, text=l, bg="white").pack(anchor="w")
            tk.Entry(f, textvariable=v, bg="#f1f2f6", bd=0).pack(fill="x", pady=5, ipady=4)
        
        tk.Label(f, text="Select Room", bg="white").pack(anchor="w")
        self.cur.execute("SELECT rn FROM rooms WHERE status='Available'")
        avail = [r[0] for r in self.cur.fetchall()]
        self.cr = ttk.Combobox(f, values=avail, state="readonly"); self.cr.pack(fill="x", pady=10)
        tk.Button(f, text="CONFIRM BOOKING", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), command=self.book).pack(fill="x", pady=20, ipady=10)

        hist_f = tk.LabelFrame(main_f, text="Lifetime Customer Records", bg="white", padx=10, pady=10)
        hist_f.pack(side="right", fill="both", expand=True)
        self.h_tab = ttk.Treeview(hist_f, columns=("d","n","c","r"), show="headings")
        for c,h in [("d","Date"),("n","Name"),("c","Contact"),("r","Room")]: self.h_tab.heading(c,text=h); self.h_tab.column(c, width=100)
        self.h_tab.pack(fill="both", expand=True)
        self.cur.execute("SELECT date, name, contact, room FROM sales ORDER BY id DESC")
        for record in self.cur.fetchall(): self.h_tab.insert('', 'end', values=record)

    def book(self):
        r_no = self.cr.get()
        if not r_no or not self.cn.get(): return
        self.cur.execute("SELECT price FROM rooms WHERE rn=?", (r_no,))
        price = self.cur.fetchone()[0]
        tot = price * int(self.cd.get() or 1)
        d = datetime.now().strftime("%d-%m-%Y")
        
        # Save to Sales and Update Room
        self.cur.execute("INSERT INTO sales (date, name, contact, room, bill) VALUES (?,?,?,?,?)", (d, self.cn.get(), self.cc.get(), r_no, tot))
        self.cur.execute("UPDATE rooms SET status='Occupied' WHERE rn=?", (r_no,))
        self.conn.commit()
        
        self.active_bookings[r_no] = [self.cn.get(), tot] # For immediate checkout sync
        self.switch_page("sales")

    # ================= PAYMENTS & SALARY (SQL) =================
    def show_c_pay(self):
        main_f = tk.Frame(self.content, bg="#f4f7f6", padx=20, pady=20); main_f.pack(fill="both", expand=True)
        t_f = tk.Frame(main_f, bg="white", padx=10, pady=10); t_f.pack(side="left", fill="both", expand=True)
        self.cp_tab = ttk.Treeview(t_f, columns=("r", "g", "b"), show="headings")
        for c, h in [("r", "Room"), ("g", "Guest"), ("b", "Bill")]: self.cp_tab.heading(c, text=h)
        self.cp_tab.pack(fill="both", expand=True)
        
        self.cur.execute("SELECT rooms.rn, sales.name, sales.bill FROM rooms JOIN sales ON rooms.rn = sales.room WHERE rooms.status='Occupied'")
        for row in self.cur.fetchall(): self.cp_tab.insert('', 'end', values=(row[0], row[1], f"₹{row[2]}"))
        
        tk.Button(main_f, text="RECEIVE & CHECKOUT", bg="#e67e22", fg="white", font=("Arial", 10, "bold"), command=self.checkout).pack(side="right", padx=20, ipady=15)

    def checkout(self):
        sel = self.cp_tab.selection()
        if sel:
            v = self.cp_tab.item(sel[0])['values']
            rm = str(v[0]); guest = v[1]; amt = v[2]
            d = datetime.now().strftime("%d-%m-%Y")
            
            self.cur.execute("UPDATE rooms SET status='Available' WHERE rn=?", (rm,))
            self.cur.execute("INSERT INTO history (date, ref, name, amt) VALUES (?,?,?,?)", (d, f"Room {rm}", guest, amt))
            self.conn.commit()
            self.switch_page("c_pay")

    def show_sal(self):
        main_f = tk.Frame(self.content, bg="#f4f7f6", padx=20, pady=20); main_f.pack(fill="both", expand=True)
        self.s_tab = ttk.Treeview(main_f, columns=("i","n","b","d"), show="headings")
        for c,h in [("i","ID"),("n","Name"),("b","Base"),("d","Due")]: self.s_tab.heading(c,text=h)
        self.s_tab.pack(side="left", fill="both", expand=True)
        self.cur.execute("SELECT id, name, salary, due FROM employees")
        for e in self.cur.fetchall(): self.s_tab.insert('', 'end', values=e)
        
        f = tk.Frame(main_f, bg="white", padx=20, pady=20); f.pack(side="right", fill="y")
        self.sa = tk.Entry(f, font=("Arial", 14), bg="#f1f2f6", bd=0); self.sa.pack(pady=10, ipady=5)
        tk.Button(f, text="PAY TO BANK", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), command=self.pay_sal).pack(fill="x", ipady=10)

    def pay_sal(self):
        sel = self.s_tab.selection()
        if sel:
            e_id = self.s_tab.item(sel[0])['values'][0]; amt = int(self.sa.get() or 0)
            d = datetime.now().strftime("%d-%m-%Y")
            self.cur.execute("UPDATE employees SET due = due - ? WHERE id=?", (amt, str(e_id)))
            self.cur.execute("INSERT INTO history (date, ref, name, amt) VALUES (?,?,?,?)", (d, "Salary", e_id, f"₹{amt}"))
            self.conn.commit()
            self.switch_page("sal")

    def show_hist(self):
        t_f = tk.Frame(self.content, bg="white", padx=20, pady=20); t_f.pack(fill="both", expand=True)
        h_tab = ttk.Treeview(t_f, columns=("d","r","n","a"), show="headings")
        for c,h in [("d","Date"),("r","Ref"),("n","Name"),("a","Amount")]: h_tab.heading(c,text=h)
        h_tab.pack(fill="both", expand=True)
        self.cur.execute("SELECT date, ref, name, amt FROM history ORDER BY id DESC")
        for h in self.cur.fetchall(): h_tab.insert('', 'end', values=h)

if __name__ == "__main__":
    root = tk.Tk(); app = HotelSystem(root); root.mainloop()