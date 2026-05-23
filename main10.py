import sqlite3
import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import os
import shutil

# ==================== قاعدة البيانات ====================
def init_db():
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, course TEXT NOT NULL,
            total_fee REAL NOT NULL, paid_fee REAL NOT NULL, remaining_fee REAL NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments_log (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER, student_name TEXT,
            amount_paid REAL, payment_date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL UNIQUE,
            course_price REAL NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    """)
    cursor.execute("INSERT OR IGNORE INTO users (username, password) VALUES ('admin', '1234')")

def get_courses_list():
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    cursor.execute("SELECT course_name FROM courses ORDER BY course_name ASC")
    # 🔥 تعديل السطر التالي لاستخلاص النص الصافي من الـ Tuple
    courses = [row[0] for row in cursor.fetchall()]
    conn.close()
    return courses if courses else ["لا توجد كورسـات"]

def on_course_select(selected_course):
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    cursor.execute("SELECT course_price FROM courses WHERE course_name = ?", (selected_course,))
    row = cursor.fetchone()
    conn.close()
    if row:
        entry_total.delete(0, ctk.END)
        # 🔥 تعديل السطر التالي لاستخلاص السعر الصافي بدون أقواس وفواصل
        entry_total.insert(0, str(row[0])) 
def create_auto_backup():
    """أخذ نسخة احتياطية من قاعدة البيانات تلقائياً وتسميتها بالتاريخ"""
    try:
        import os
        import shutil
        source_db = "institute_v2.db"
        if os.path.exists(source_db):
            backup_folder = "backups"
            if not os.path.exists(backup_folder):
                os.makedirs(backup_folder)
            current_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            backup_db = os.path.join(backup_folder, f"backup_{current_time}.db")
            shutil.copy2(source_db, backup_db)
            backups = sorted([os.path.join(backup_folder, f) for f in os.listdir(backup_folder) if f.endswith('.db')])
            while len(backups) > 30:
                os.remove(backups.pop(0))
    except Exception as e:
        print(f"خطأ في النسخ الاحتياطي: {e}")

def show_login_window():
    """عرض نافذة تسجيل الدخول وحماية النظام"""
    root.withdraw() # إخفاء النافذة الرئيسية للمعهد مؤقتاً
    
    login_win = ctk.CTkToplevel()
    login_win.title("تسجيل الدخول - نظام إدارة المعهد")
    login_win.geometry("380x300")
    login_win.resizable(False, False)
    login_win.attributes("-topmost", True)
    login_win.grab_set()
    login_win.columnconfigure(0, weight=1)
    
    ctk.CTkLabel(login_win, text="🔒 تسجيل دخول النظام", font=("Arial", 16, "bold"), text_color="#4f8ef7").grid(row=0, column=0, pady=(25,15))
    
    user_entry = ctk.CTkEntry(login_win, placeholder_text="اسم المستخدم", justify="right", width=240, height=35)
    user_entry.grid(row=1, column=0, pady=8)
    user_entry.insert(0, "admin") # حساب افتراضي للتجربة
    
    pass_entry = ctk.CTkEntry(login_win, placeholder_text="كلمة المرور", show="*", justify="right", width=240, height=35)
    pass_entry.grid(row=2, column=0, pady=8)
    
    status_label = ctk.CTkLabel(login_win, text="", font=("Arial", 11), text_color="#ef4444")
    status_label.grid(row=3, column=0, pady=2)
        # 💥 زراعة الحساب الافتراضي فوراً للتأكد من وجوده في الداتابيز الحالية
    try:
        conn = sqlite3.connect("institute_v2.db")
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (username, password) VALUES ('admin', '1234')")
        conn.commit()
        conn.close()
    except:
        pass

    def check_credentials():
        u = user_entry.get().strip()
        p = pass_entry.get().strip()
        
        if not u or not p:
            status_label.configure(text="⚠️ الرجاء إدخال البيانات كاملة")
            return
            
        conn = sqlite3.connect("institute_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (u, p))
        user_found = cursor.fetchone()
        conn.close()
        
        if user_found:
            login_win.destroy()
            root.deiconify() # إظهار نافذة المعهد الرئيسية بعد نجاح الدخول
            do_search()
        else:
            status_label.configure(text="❌ اسم المستخدم أو كلمة المرور خاطئة!")
              # ➕ زر الدخول
    ctk.CTkButton(login_win, text="دخول", fg_color="#22c55e", hover_color="#16a34a", 
                  font=("Arial", 12, "bold"), width=240, height=35, 
                  command=check_credentials).grid(row=4, column=0, pady=(10,5))
    
    # ❌ في حال إغلاق نافذة الدخول من علامة X يتم إغلاق البرنامج بالكامل
    login_win.protocol("WM_DELETE_WINDOW", root.quit)
  
    ctk.CTkButton(login_win, text="دخول", fg_color="#22c55e", hover_color="#16a34a", font=("Arial", 12, "bold"), width=240, height=35, command=check_credentials).grid(row=4, column=0, pady=(10,5))
    login_win.protocol("WM_DELETE_WINDOW", root.quit)

    conn.commit()
    conn.close()

# ==================== الألوان والثيمات ====================
THEMES = {
    "داكن": {
        "mode": "dark",
        "sidebar_bg":    "#0f1117",
        "header_bg":     "#1a1d27",
        "main_bg":       "#13161f",
        "card_bg":       "#1e2130",
        "card_border":   "#2a2d3e",
        "accent":        "#4f8ef7",
        "accent2":       "#7c3aed",
        "success":       "#22c55e",
        "danger":        "#ef4444",
        "warning":       "#f59e0b",
        "text_primary":  "#f1f5f9",
        "text_secondary":"#94a3b8",
        "tv_bg":         "#1e2130",
        "tv_fg":         "#f1f5f9",
        "tv_head_bg":    "#0f1117",
        "tv_head_fg":    "#94a3b8",
        "paid_color":    "#22c55e",
        "nav_active":    "#4f8ef7",
        "nav_hover":     "#2a2d3e",
        "separator":     "#2a2d3e",
    },
    "فاتح": {
        "mode": "light",
        "sidebar_bg":    "#1e293b",
        "header_bg":     "#ffffff",
        "main_bg":       "#f1f5f9",
        "card_bg":       "#ffffff",
        "card_border":   "#e2e8f0",
        "accent":        "#3b82f6",
        "accent2":       "#7c3aed",
        "success":       "#16a34a",
        "danger":        "#dc2626",
        "warning":       "#d97706",
        "text_primary":  "#0f172a",
        "text_secondary":"#64748b",
        "tv_bg":         "#ffffff",
        "tv_fg":         "#0f172a",
        "tv_head_bg":    "#f8fafc",
        "tv_head_fg":    "#64748b",
        "paid_color":    "#16a34a",
        "nav_active":    "#3b82f6",
        "nav_hover":     "#334155",
        "separator":     "#e2e8f0",
    },
    "أزرق": {
        "mode": "dark",
        "sidebar_bg":    "#0a0f1e",
        "header_bg":     "#0d1526",
        "main_bg":       "#0a0f1e",
        "card_bg":       "#0d1a2e",
        "card_border":   "#1a2d4a",
        "accent":        "#00d4ff",
        "accent2":       "#0ea5e9",
        "success":       "#06b6d4",
        "danger":        "#f43f5e",
        "warning":       "#fbbf24",
        "text_primary":  "#e0f2fe",
        "text_secondary":"#7dd3fc",
        "tv_bg":         "#0d1a2e",
        "tv_fg":         "#e0f2fe",
        "tv_head_bg":    "#0a0f1e",
        "tv_head_fg":    "#7dd3fc",
        "paid_color":    "#06b6d4",
        "nav_active":    "#00d4ff",
        "nav_hover":     "#1a2d4a",
        "separator":     "#1a2d4a",
    },
}

current_theme = "داكن"
current_page  = "students"

# ==================== بناء الواجهة ====================
init_db()
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("نظام إدارة المعهد")
root.geometry("1100x660")
root.minsize(900, 560)
root.rowconfigure(0, weight=1)
root.columnconfigure(0, weight=1)

# الإطار الرئيسي
main_frame = ctk.CTkFrame(root, fg_color="#13161f", corner_radius=0)
main_frame.grid(row=0, column=0, sticky="nsew")
main_frame.rowconfigure(0, weight=1)
main_frame.columnconfigure(1, weight=1)

# ==================== Sidebar ====================
sidebar = ctk.CTkFrame(main_frame, fg_color="#0f1117", corner_radius=0, width=230)
sidebar.grid(row=0, column=0, sticky="nsew")
sidebar.grid_propagate(False)
sidebar.rowconfigure(10, weight=1)

# شعار
logo_frame = ctk.CTkFrame(sidebar, fg_color="#0f1117", height=72)
logo_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
logo_frame.grid_propagate(False)
logo_frame.columnconfigure(0, weight=1)

ctk.CTkLabel(logo_frame, text="🏛", font=("Segoe UI Emoji", 24)).grid(row=0, column=0, pady=(18,0))
ctk.CTkLabel(logo_frame, text="إدارة المعهد", font=("Arial", 13, "bold"),
             text_color="#f1f5f9").grid(row=1, column=0, pady=(0,14))

# فاصل
sep1 = ctk.CTkFrame(sidebar, fg_color="#2a2d3e", height=1)
sep1.grid(row=1, column=0, sticky="ew", padx=16)

# أزرار التنقل
nav_buttons = {}

def make_nav_btn(sidebar_ref, row, icon, label, page_id):
    btn = ctk.CTkButton(
        sidebar_ref,
        text=f"  {icon}  {label}",
        anchor="w",
        font=("Arial", 12),
        height=42,
        corner_radius=8,
        fg_color="transparent",
        hover_color="#2a2d3e",
        text_color="#94a3b8",
        border_spacing=12,
        command=lambda p=page_id: switch_page(p)
    )
    btn.grid(row=row, column=0, sticky="ew", padx=10, pady=2)
    nav_buttons[page_id] = btn

make_nav_btn(sidebar, 2, "👥", "الطلاب",    "students")
make_nav_btn(sidebar, 3, "💵", "الأقساط",   "payments")
make_nav_btn(sidebar, 4, "📊", "التقارير",  "reports")
make_nav_btn(sidebar, 5, "⚙️", "الإعدادات", "settings")

# فاصل سفلي
sep2 = ctk.CTkFrame(sidebar, fg_color="#2a2d3e", height=1)
sep2.grid(row=10, column=0, sticky="ew", padx=16, pady=8)

# الإحصائيات السريعة في الـ Sidebar
stats_frame = ctk.CTkFrame(sidebar, fg_color="#1e2130", corner_radius=10)
stats_frame.grid(row=11, column=0, sticky="ew", padx=10, pady=6)
stats_frame.columnconfigure(0, weight=1)

lbl_stat_total  = ctk.CTkLabel(stats_frame, text="الطلاب الكلي\n—", font=("Arial", 10),
                                text_color="#94a3b8", justify="center")
lbl_stat_total.grid(row=0, column=0, pady=(8,4))

lbl_stat_debt   = ctk.CTkLabel(stats_frame, text="متأخرون\n—", font=("Arial", 10),
                                text_color="#ef4444", justify="center")
lbl_stat_debt.grid(row=1, column=0, pady=4)

lbl_stat_paid   = ctk.CTkLabel(stats_frame, text="مسددون\n—", font=("Arial", 10),
                                text_color="#22c55e", justify="center")
lbl_stat_paid.grid(row=2, column=0, pady=(4,8))

# ==================== المنطقة اليمنى ====================
right_area = ctk.CTkFrame(main_frame, fg_color="#13161f", corner_radius=0)
right_area.grid(row=0, column=1, sticky="nsew")
right_area.rowconfigure(1, weight=1)
right_area.columnconfigure(0, weight=1)

# ==================== Header ====================
header = ctk.CTkFrame(right_area, fg_color="#1a1d27", corner_radius=0, height=58)
header.grid(row=0, column=0, sticky="ew")
header.grid_propagate(False)
header.columnconfigure(0, weight=1)

lbl_page_title = ctk.CTkLabel(header, text="👥  الطلاب",
                               font=("Arial", 16, "bold"), text_color="#f1f5f9", anchor="w")
lbl_page_title.grid(row=0, column=0, padx=20, pady=16, sticky="w")

# أزرار الثيم في الـ header
theme_box = ctk.CTkFrame(header, fg_color="transparent")
theme_box.grid(row=0, column=1, padx=16, pady=8, sticky="e")

for tn in THEMES:
    b = ctk.CTkButton(theme_box, text=tn, width=70, height=28,
                      font=("Arial", 11),
                      fg_color="#2a2d3e", hover_color="#3a3d4e",
                      text_color="#94a3b8",
                      corner_radius=6,
                      command=lambda t=tn: apply_theme(t))
    b.pack(side="left", padx=3)

# ==================== صفحات المحتوى ====================
content_area = ctk.CTkFrame(right_area, fg_color="#13161f", corner_radius=0)
content_area.grid(row=1, column=0, sticky="nsew", padx=16, pady=10)
content_area.rowconfigure(0, weight=1)
content_area.columnconfigure(0, weight=1)

pages = {}

def make_page(name):
    f = ctk.CTkFrame(content_area, fg_color="transparent", corner_radius=0)
    f.grid(row=0, column=0, sticky="nsew")
    f.grid_remove()
    f.columnconfigure(0, weight=1)
    pages[name] = f
    return f

# ─────────────── صفحة الطلاب ───────────────
page_students = make_page("students")
page_students.rowconfigure(2, weight=1)

# شريط البحث
search_bar = ctk.CTkFrame(page_students, fg_color="#1e2130", corner_radius=10, height=48)
search_bar.grid(row=0, column=0, sticky="ew", pady=(0,8))
search_bar.grid_propagate(False)
search_bar.columnconfigure(1, weight=1)

ctk.CTkLabel(search_bar, text="🔍", font=("Arial", 14), text_color="#4f8ef7").grid(
    row=0, column=0, padx=(14,4), pady=10)
entry_search = ctk.CTkEntry(search_bar, placeholder_text="ابحث بالاسم أو الكورس أو الرقم...",
                             justify="right", font=("Arial", 12),
                             fg_color="#2a2d3e", border_color="#3a3d4e", text_color="#f1f5f9",
                             border_width=1, corner_radius=8)
entry_search.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

filter_var = ctk.StringVar(value="الكل")
filter_frame = ctk.CTkFrame(search_bar, fg_color="transparent")
filter_frame.grid(row=0, column=2, padx=8)

lbl_count = ctk.CTkLabel(search_bar, text="0 طالب", font=("Arial", 10),
                          text_color="#94a3b8")
lbl_count.grid(row=0, column=3, padx=10)

ctk.CTkButton(search_bar, text="مسح ✖", width=70, height=30,
              fg_color="#2a2d3e", hover_color="#3a3d4e", text_color="#94a3b8",
              font=("Arial", 11), corner_radius=6,
              command=lambda: (entry_search.delete(0,"end"), filter_var.set("الكل"), do_search())
              ).grid(row=0, column=4, padx=10)

# أزرار الإجراءات
btn_bar = ctk.CTkFrame(page_students, fg_color="transparent")
btn_bar.grid(row=1, column=0, sticky="ew", pady=(0,6))

def style_btn(parent, text, color, hover, cmd, side="right", icon=None):
    t = f"{icon}  {text}" if icon else text
    b = ctk.CTkButton(parent, text=t, fg_color=color, hover_color=hover,
                      height=32, corner_radius=7, font=("Arial", 11, "bold"),
                      command=cmd)
    b.pack(side=side, padx=4)
    return b

# الجدول
table_frame = ctk.CTkFrame(page_students, fg_color="#1e2130", corner_radius=10)
table_frame.grid(row=2, column=0, sticky="nsew")
table_frame.rowconfigure(0, weight=1)
table_frame.columnconfigure(0, weight=1)

style = ttk.Style()
style.theme_use("clam")
style.configure("Modern.Treeview",
    background="#1e2130", foreground="#f1f5f9",
    fieldbackground="#1e2130", rowheight=28,
    font=("Arial", 11), borderwidth=0)
style.configure("Modern.Treeview.Heading",
    background="#0f1117", foreground="#94a3b8",
    font=("Arial", 10, "bold"), borderwidth=0, relief="flat")
style.map("Modern.Treeview",
    background=[("selected", "#2d3a5e")])

table = ttk.Treeview(table_frame,
                     columns=("id","name","course","total","paid","remaining"),
                     show="headings", style="Modern.Treeview")

cols = [("id","#",55), ("name","اسم الطالب",0), ("course","الكورس",0),
        ("total","إجمالي الرسوم",130), ("paid","المدفوع",120), ("remaining","المتبقي",120)]
for col, text, w in cols:
    table.heading(col, text=text)
    if w == 0:
        table.column(col, anchor="center", minwidth=130, stretch=True)
    else:
        table.column(col, anchor="center", width=w, minwidth=w, stretch=False)

table.tag_configure("debtor", foreground="#ef4444")
table.tag_configure("paid",   foreground="#22c55e")

scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
table.configure(yscrollcommand=scrollbar.set)
table.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
scrollbar.grid(row=0, column=1, sticky="ns", pady=2)

# ───────
# ─────────────── صفحة الأقساط ───────────────
page_payments = make_page("payments")
page_payments.rowconfigure(1, weight=1)
page_payments.columnconfigure(0, weight=1)
page_payments.columnconfigure(1, weight=1)

def card(parent, row, col, title, color):
    f = ctk.CTkFrame(parent, fg_color="#1e2130", corner_radius=12,
                     border_width=1, border_color="#2a2d3e")
    f.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
    f.columnconfigure(0, weight=1)
    ctk.CTkLabel(f, text=title, font=("Arial", 13, "bold"),
                 text_color=color).grid(row=0, column=0, pady=(14,8), padx=16, sticky="ew")
    return f

# بطاقة: تسجيل طالب
c_reg = card(page_payments, 0, 0, "➕  تسجيل طالب جديد", "#22c55e")
c_reg.columnconfigure(0, weight=1)
c_reg.columnconfigure(1, weight=1)

entry_name   = ctk.CTkEntry(c_reg, placeholder_text="الاسم الكامل", justify="right",
                             fg_color="#2a2d3e", border_color="#3a3d4e", text_color="#f1f5f9",
                             corner_radius=7, border_width=1)
entry_name.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

# استبدال حقل الكورس القديم بقائمة منسدلة
entry_course = ctk.CTkComboBox(c_reg, values=get_courses_list(), justify="right",
                               fg_color="#2a2d3e", border_color="#3a3d4e", text_color="#f1f5f9",
                               corner_radius=7, border_width=1, command=on_course_select)
entry_course.grid(row=1, column=0, padx=10, pady=5, sticky="ew")


entry_total  = ctk.CTkEntry(c_reg, placeholder_text="إجمالي الرسوم", justify="right",
                             fg_color="#2a2d3e", border_color="#3a3d4e", text_color="#f1f5f9",
                             corner_radius=7, border_width=1)
entry_total.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

entry_paid   = ctk.CTkEntry(c_reg, placeholder_text="المدفوع الآن", justify="right",
                             fg_color="#2a2d3e", border_color="#3a3d4e", text_color="#f1f5f9",
                             corner_radius=7, border_width=1)
entry_paid.grid(row=2, column=0, padx=10, pady=5, sticky="ew")



lbl_status_add = ctk.CTkLabel(c_reg, text="", font=("Arial", 10, "bold"), wraplength=260)
lbl_status_add.grid(row=4, column=0, columnspan=2, pady=(0,10))

# بطاقة: دفع قسط
c_ins = card(page_payments, 0, 1, "💵  دفع قسط", "#4f8ef7")
c_ins.columnconfigure(0, weight=1)
c_ins.columnconfigure(1, weight=1)

entry_id     = ctk.CTkEntry(c_ins, placeholder_text="رقم الطالب ID", justify="right",
                             fg_color="#2a2d3e", border_color="#3a3d4e", text_color="#f1f5f9",
                             corner_radius=7, border_width=1)
entry_id.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

entry_amount = ctk.CTkEntry(c_ins, placeholder_text="مبلغ القسط", justify="right",
                             fg_color="#2a2d3e", border_color="#3a3d4e", text_color="#f1f5f9",
                             corner_radius=7, border_width=1)
entry_amount.grid(row=1, column=0, padx=10, pady=5, sticky="ew")



lbl_status_pay = ctk.CTkLabel(c_ins, text="", font=("Arial", 10, "bold"), wraplength=260)
lbl_status_pay.grid(row=3, column=0, columnspan=2, pady=(0,10))

# آخر العمليات
log_card = ctk.CTkFrame(page_payments, fg_color="#1e2130", corner_radius=12,
                         border_width=1, border_color="#2a2d3e")
log_card.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)
log_card.rowconfigure(1, weight=1)
log_card.columnconfigure(0, weight=1)

ctk.CTkLabel(log_card, text="📜  سجل المدفوعات", font=("Arial", 12, "bold"),
             text_color="#94a3b8").grid(row=0, column=0, sticky="w", padx=16, pady=(10,4))

txt_log = ctk.CTkTextbox(log_card, font=("Arial", 11), fg_color="#1e2130",
                          text_color="#94a3b8", corner_radius=0)
txt_log.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0,8))

# ─────────────── صفحة التقارير ───────────────
page_reports = make_page("reports")
page_reports.rowconfigure(1, weight=1)
page_reports.columnconfigure(0, weight=1)
page_reports.columnconfigure(1, weight=1)

# بطاقات الإحصائيات
kpi_frame = ctk.CTkFrame(page_reports, fg_color="transparent")
kpi_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0,10))
kpi_frame.columnconfigure((0,1,2,3), weight=1)

def kpi_card(parent, col, icon, label, color):
    f = ctk.CTkFrame(parent, fg_color="#1e2130", corner_radius=12,
                     border_width=1, border_color="#2a2d3e")
    f.grid(row=0, column=col, padx=6, sticky="nsew")
    ctk.CTkLabel(f, text=icon, font=("Segoe UI Emoji", 20)).pack(pady=(14,2))
    val_lbl = ctk.CTkLabel(f, text="—", font=("Arial", 22, "bold"), text_color=color)
    val_lbl.pack()
    ctk.CTkLabel(f, text=label, font=("Arial", 10), text_color="#94a3b8").pack(pady=(0,12))
    return val_lbl

kpi_total   = kpi_card(kpi_frame, 0, "👥", "إجمالي الطلاب",   "#f1f5f9")
kpi_safe    = kpi_card(kpi_frame, 1, "💰", "الخزينة (جنيه)",   "#22c55e")
kpi_debtors = kpi_card(kpi_frame, 2, "⚠️",  "متأخرون",          "#ef4444")
kpi_settled = kpi_card(kpi_frame, 3, "✅",  "مسددون",           "#4f8ef7")

# بطاقة: قائمة المتأخرين
debt_card = ctk.CTkFrame(page_reports, fg_color="#1e2130", corner_radius=12,
                          border_width=1, border_color="#2a2d3e")
debt_card.grid(row=1, column=0, sticky="nsew", padx=(0,6), pady=4)
debt_card.rowconfigure(1, weight=1)
debt_card.columnconfigure(0, weight=1)

ctk.CTkLabel(debt_card, text="⚠️  الطلاب المتأخرون", font=("Arial", 12, "bold"),
             text_color="#ef4444").grid(row=0, column=0, sticky="w", padx=14, pady=(10,4))
txt_debtors = ctk.CTkTextbox(debt_card, font=("Arial", 11),
                               fg_color="#1e2130", text_color="#ef4444", corner_radius=0)
txt_debtors.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0,8))

# بطاقة: آخر الدفعات
pay_card = ctk.CTkFrame(page_reports, fg_color="#1e2130", corner_radius=12,
                         border_width=1, border_color="#2a2d3e")
pay_card.grid(row=1, column=1, sticky="nsew", padx=(6,0), pady=4)
pay_card.rowconfigure(1, weight=1)
pay_card.columnconfigure(0, weight=1)

ctk.CTkLabel(pay_card, text="📜  آخر عمليات الدفع", font=("Arial", 12, "bold"),
             text_color="#22c55e").grid(row=0, column=0, sticky="w", padx=14, pady=(10,4))
txt_pay_log = ctk.CTkTextbox(pay_card, font=("Arial", 11),
                               fg_color="#1e2130", text_color="#94a3b8", corner_radius=0)
txt_pay_log.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0,8))

#──────── صفحة الإعدادات ───────────────

#──────── صفحة الإعدادات المحدثة ───────────────
page_settings = make_page("settings")
page_settings.columnconfigure(0, weight=1)

ctk.CTkLabel(page_settings, text="⚙️  الإعدادات والنظام", font=("Arial", 16, "bold"),
             text_color="#f1f5f9").grid(row=0, column=0, pady=(10,15), sticky="ew")

# 1️⃣ كارت المظهر والثيمات
set_card = ctk.CTkFrame(page_settings, fg_color="#1e2130", corner_radius=12,
                         border_width=1, border_color="#2a2d3e")
set_card.grid(row=1, column=0, padx=30, pady=5, sticky="ew")
set_card.columnconfigure((0, 1, 2), weight=1)

ctk.CTkLabel(set_card, text="🎨  اختر مظهر الواجهة المناسب", font=("Arial", 12, "bold"),
             text_color="#94a3b8").grid(row=0, column=0, columnspan=3, pady=(10,8))

for i, tn in enumerate(THEMES):
    ctk.CTkButton(set_card, text=tn, width=120, height=34,
                  fg_color="#2a2d3e", hover_color="#3a3d4e",
                  font=("Arial", 12, "bold"), text_color="#f1f5f9",
                  corner_radius=8,
                  command=lambda t=tn: apply_theme(t)
                  ).grid(row=1, column=i, padx=10, pady=(0,14))


# 2️⃣ كارت إدارة الكورسات والتخصصات (موسع ومصلح)
course_set_card = ctk.CTkFrame(page_settings, fg_color="#1e2130", corner_radius=12, 
                               border_width=1, border_color="#2a2d3e")
course_set_card.grid(row=2, column=0, padx=30, pady=15, sticky="ew")
course_set_card.columnconfigure((0, 1, 2), weight=1)

ctk.CTkLabel(course_set_card, text="📚 إدارة الكورسات والتخصصات", font=("Arial", 13, "bold"), 
             text_color="#4f8ef7").grid(row=0, column=0, columnspan=3, pady=(15,10))

# حقول المدخلات للكورس الجديد
c_name_entry = ctk.CTkEntry(course_set_card, placeholder_text="اسم الكورس الجديد", justify="right", height=35)
c_name_entry.grid(row=1, column=2, padx=15, pady=8, sticky="ew")

c_price_entry = ctk.CTkEntry(course_set_card, placeholder_text="سعر الكورس بالجنيه", justify="right", height=35)
c_price_entry.grid(row=1, column=1, padx=15, pady=8, sticky="ew")


# دوال الأزرار مصاغة ومربوطة بشكل مباشر وصحيح
def btn_add_course_action():
    n = c_name_entry.get().strip()
    p = c_price_entry.get().strip()
    if not n or not p:
        return
    try:
        conn = sqlite3.connect("institute_v2.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO courses (course_name, course_price) VALUES (?,?)", (n, float(p)))
        conn.commit()
        conn.close()
        
        # تحديث فوري للقوائم
        updated = get_courses_list()
        entry_course.configure(values=updated)
        delete_course_box.configure(values=updated)
        delete_course_box.set(updated[0] if updated else "")
        
        c_name_entry.delete(0, ctk.END)
        c_price_entry.delete(0, ctk.END)
    except:
        pass

def btn_delete_course_action():
    target = delete_course_box.get()
    if target and target != "لا توجد كورسـات":
        conn = sqlite3.connect("institute_v2.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM courses WHERE course_name = ?", (target,))
        conn.commit()
        conn.close()
        
        updated = get_courses_list()
        entry_course.configure(values=updated)
        delete_course_box.configure(values=updated)
        delete_course_box.set(updated[0] if updated else "لا توجد كورسـات")


# ربط الأزرار بالدوال الجديدة مباشرة
ctk.CTkButton(course_set_card, text="➕ إضافة كورس جديد", fg_color="#22c55e", hover_color="#16a34a", 
              font=("Arial", 12, "bold"), height=35,
              command=btn_add_course_action).grid(row=1, column=0, padx=15, pady=8, sticky="ew")

# فاصل داخلي مريح للعين
sep_inner = ctk.CTkFrame(course_set_card, fg_color="#2a2d3e", height=1)
sep_inner.grid(row=2, column=0, columnspan=3, sticky="ew", padx=15, pady=15)

# إدارة حذف الكورسات الحالية
ctk.CTkLabel(course_set_card, text="🗑️ اختر الكورس المراد حذفه من النظام:", font=("Arial", 11), 
             text_color="#94a3b8").grid(row=3, column=1, columnspan=2, padx=15, pady=5, sticky="e")

delete_course_box = ctk.CTkComboBox(course_set_card, values=get_courses_list(), justify="right", height=35)
delete_course_box.grid(row=4, column=1, columnspan=2, padx=15, pady=5, sticky="ew")

ctk.CTkButton(course_set_card, text="🗑️ حذف الكورس المحدد", fg_color="#ef4444", hover_color="#dc2626", 
              font=("Arial", 12, "bold"), height=35,
              command=btn_delete_course_action).grid(row=4, column=0, padx=15, pady=5, sticky="ew")

# ==================== منطق الدوال ====================
def create_auto_backup():
    """أخذ نسخة احتياطية من قاعدة البيانات تلقائياً وتسميتها بالتاريخ"""
    try:
        source_db = "institute_v2.db"
        
        # التأكد من وجود ملف قاعدة البيانات أولاً
        if os.path.exists(source_db):
            # إنشاء مجلد النسخ الاحتياطية إذا لم يكن موجوداً
            backup_folder = "backups"
            if not os.path.exists(backup_folder):
                os.makedirs(backup_folder)
                
            # توليد اسم الملف بناءً على التاريخ والوقت الحاليين
            current_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            backup_db = os.path.join(backup_folder, f"backup_{current_time}.db")
            
            # نسخ الملف
            shutil.copy2(source_db, backup_db)
            
            # (إختياري) مسح النسخ القديمة جداً إذا تجاوزت 30 نسخة لتوفير المساحة
            backups = sorted([os.path.join(backup_folder, f) for f in os.listdir(backup_folder) if f.endswith('.db')])
            while len(backups) > 30:
                os.remove(backups.pop(0))
    except Exception as e:
        print(f"خطأ في النسخ الاحتياطي: {e}")


def do_search(*args):
    refresh_table(entry_search.get().strip(), filter_var.get())

def refresh_table(filter_text="", filter_status="الكل"):
    for row in table.get_children():
        table.delete(row)
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    query = "SELECT id,name,course,total_fee,paid_fee,remaining_fee FROM students WHERE 1=1"
    params = []
    if filter_text:
        query += " AND (name LIKE ? OR course LIKE ? OR CAST(id AS TEXT) LIKE ?)"
        like = f"%{filter_text}%"
        params += [like, like, like]
    if filter_status == "متأخرون":
        query += " AND remaining_fee > 0"
    elif filter_status == "مسددون":
        query += " AND remaining_fee = 0"
    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    for row in rows:
        tag = "debtor" if row[5] > 0 else "paid"
        table.insert("", ctk.END, values=row, tags=(tag,))
    conn.close()
    lbl_count.configure(text=f"{len(rows)} طالب")
    update_sidebar_stats()

def update_sidebar_stats():
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM students WHERE remaining_fee > 0")
    debt  = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM students WHERE remaining_fee = 0")
    paid  = cursor.fetchone()[0]
    conn.close()
    lbl_stat_total.configure(text=f"الطلاب الكلي\n{total}")
    lbl_stat_debt.configure(text=f"متأخرون\n{debt}")
    lbl_stat_paid.configure(text=f"مسددون\n{paid}")

def add_student_logic():
    name   = entry_name.get().strip()
    course = entry_course.get().strip()
    total  = entry_total.get().strip()
    paid   = entry_paid.get().strip()
    if not name or not course or not total or not paid:
        lbl_status_add.configure(text="⚠️ ملء جميع الخانات!", text_color="#ef4444")
        return
    try:
        tv, pv = float(total), float(paid)
        if tv < 0 or pv < 0 or pv > tv:
            lbl_status_add.configure(text="⚠️ أرقام غير منطقية!", text_color="#ef4444")
            return
        conn = sqlite3.connect("institute_v2.db")
        cursor = conn.cursor()

        # 🚀 فحص تكرار الاسم (الحل للمشكلة الثانية)
        cursor.execute("SELECT id FROM students WHERE name = ?", (name,))
        if cursor.fetchone():
            lbl_status_add.configure(text="⚠️ هذا الاسم مسجل مسبقاً!", text_color="#f59e0b")
            conn.close()
            return

        # تنفيذ عملية الإدخال الأصلية بعد نجاح الفحص
        cursor.execute(
            "INSERT INTO students(name,course,total_fee,paid_fee,remaining_fee) VALUES(?,?,?,?,?)",
            (name, course, tv, pv, tv - pv))

        conn.commit(); conn.close()
        lbl_status_add.configure(text=f"✓ تمت إضافة {name}", text_color="#22c55e")
        for e in [entry_name, entry_course, entry_total, entry_paid]:
            e.delete(0, ctk.END)
        do_search()
        update_log_box()
    except ValueError:
        lbl_status_add.configure(text="⚠️ أرقام خاطئة!", text_color="#ef4444")

def pay_installment_logic():
    sid_str = entry_id.get().strip()
    amt_str = entry_amount.get().strip()
    if not sid_str or not amt_str:
        lbl_status_pay.configure(text="⚠️ املأ الخانات!", text_color="#ef4444")
        return
    try:
        s_id, pay_val = int(sid_str), float(amt_str)
        if pay_val <= 0: return
        conn = sqlite3.connect("institute_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT name,paid_fee,remaining_fee FROM students WHERE id=?", (s_id,))
        student = cursor.fetchone()
        if student:
            s_name, cur_paid, cur_rem = student
            if pay_val > cur_rem:
                lbl_status_pay.configure(text="⚠️ المبلغ أكبر من المتبقي!", text_color="#ef4444")
                conn.close(); return
            cursor.execute("UPDATE students SET paid_fee=?,remaining_fee=? WHERE id=?",
                           (cur_paid + pay_val, cur_rem - pay_val, s_id))
            cursor.execute(
                "INSERT INTO payments_log(student_id,student_name,amount_paid,payment_date) VALUES(?,?,?,?)",
                (s_id, s_name, pay_val, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
            lbl_status_pay.configure(text=f"✓ تم دفع قسط {s_name}", text_color="#22c55e")
            entry_id.delete(0, ctk.END); entry_amount.delete(0, ctk.END)
            do_search()
            update_log_box()
        else:
            lbl_status_pay.configure(text="⚠️ رقم غير موجود!", text_color="#ef4444")
        conn.close()
    except ValueError:
        lbl_status_pay.configure(text="⚠️ بيانات رقمية فقط!", text_color="#ef4444")

def update_log_box():
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    cursor.execute("SELECT student_name,amount_paid,payment_date FROM payments_log ORDER BY log_id DESC LIMIT 20")
    logs = cursor.fetchall()
    conn.close()
    txt_log.configure(state="normal")
    txt_log.delete("1.0", ctk.END)
    if logs:
        for l in logs:
            txt_log.insert(ctk.END, f"[{l[2]}]  {l[0]}  ←  {l[1]} جنيه\n")
    else:
        txt_log.insert(ctk.END, "لا توجد عمليات بعد.")
    txt_log.configure(state="disabled")

def open_edit_window():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("تنبيه", "⚠️ حدد طالباً من الجدول أولاً!"); return
    sid = table.item(selected[0])["values"][0]
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id,name,course,total_fee,paid_fee FROM students WHERE id=?", (sid,))
    student = cursor.fetchone(); conn.close()
    if not student:
        messagebox.showerror("خطأ", "لم يتم العثور على الطالب!"); return

    win = ctk.CTkToplevel(root)
    win.title(f"تعديل الطالب #{student[0]}")
    win.geometry("420x300"); win.resizable(True,True); win.grab_set()
    win.columnconfigure(0, weight=1)

    ctk.CTkLabel(win, text="✏️  تعديل بيانات الطالب",
                 font=("Arial", 14, "bold"), text_color="#f59e0b").grid(
        row=0, column=0, pady=14, padx=20, sticky="ew")

    frame = ctk.CTkFrame(win, fg_color="#1e2130", corner_radius=10)
    frame.grid(row=1, column=0, padx=16, pady=4, sticky="nsew")
    win.rowconfigure(1, weight=1)
    frame.columnconfigure(0, weight=1); frame.columnconfigure(1, weight=1)

    labels = ["الاسم الكامل:", "الكورس:", "إجمالي الرسوم:", "المبلغ المدفوع:"]
    vals   = [student[1], student[2], str(student[3]), str(student[4])]
    entries = []
    for i, (lbl, val) in enumerate(zip(labels, vals)):
        ctk.CTkLabel(frame, text=lbl, anchor="e",
                     text_color="#94a3b8").grid(row=i, column=1, padx=10, pady=5, sticky="e")
        e = ctk.CTkEntry(frame, justify="right", fg_color="#2a2d3e",
                          border_color="#3a3d4e", text_color="#f1f5f9", corner_radius=7)
        e.insert(0, val)
        e.grid(row=i, column=0, padx=10, pady=5, sticky="ew")
        entries.append(e)

    lbl_st = ctk.CTkLabel(win, text="", font=("Arial", 11, "bold"))
    lbl_st.grid(row=2, column=0, pady=2)

    def save_edit():
        vs = [e.get().strip() for e in entries]
        if not all(vs):
            lbl_st.configure(text="⚠️ ملء جميع الحقول!", text_color="#ef4444"); return
        try:
            tv, pv = float(vs[2]), float(vs[3])
            if pv < 0 or tv < 0 or pv > tv:
                lbl_st.configure(text="⚠️ أرقام غير منطقية!", text_color="#ef4444"); return
            conn = sqlite3.connect("institute_v2.db")
            conn.cursor().execute(
                "UPDATE students SET name=?,course=?,total_fee=?,paid_fee=?,remaining_fee=? WHERE id=?",
                (vs[0], vs[1], tv, pv, tv - pv, student[0]))
            conn.commit(); conn.close()
            lbl_st.configure(text="✓ تم الحفظ!", text_color="#22c55e")
            do_search(); win.after(900, win.destroy)
        except ValueError:
            lbl_st.configure(text="⚠️ أرقام خاطئة!", text_color="#ef4444")

    ctk.CTkButton(win, text="💾  حفظ التعديلات", fg_color="#f59e0b", hover_color="#d97706",
                  height=34, corner_radius=8, font=("Arial", 12, "bold"),
                  command=save_edit).grid(row=3, column=0, pady=10, padx=16, sticky="ew")

def delete_student_logic():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("تنبيه", "⚠️ حدد طالباً من الجدول أولاً!"); return
    vals = table.item(selected[0])["values"]
    sid, sname = vals[0], vals[1]
    if messagebox.askyesno("تأكيد الحذف", f"⚠️ حذف الطالب:\n\n👤 {sname}\n\nلا يمكن التراجع!"):
        conn = sqlite3.connect("institute_v2.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE id=?", (sid,))
        cursor.execute("DELETE FROM payments_log WHERE student_id=?", (sid,))
        conn.commit(); conn.close()
        do_search()
        messagebox.showinfo("تم", f"✓ تم حذف {sname} بنجاح.")

def update_reports_page():
    conn = sqlite3.connect("institute_v2.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(paid_fee) FROM students")
    safe = cursor.fetchone()[0] or 0
    cursor.execute("SELECT COUNT(*) FROM students WHERE remaining_fee > 0")
    debt = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM students WHERE remaining_fee = 0")
    paid = cursor.fetchone()[0]
    cursor.execute("SELECT name,remaining_fee FROM students WHERE remaining_fee>0 ORDER BY remaining_fee DESC")
    debtors = cursor.fetchall()
    cursor.execute("SELECT student_name,amount_paid,payment_date FROM payments_log ORDER BY log_id DESC LIMIT 15")
    logs = cursor.fetchall()
    conn.close()

    kpi_total.configure(text=str(total))
    kpi_safe.configure(text=f"{safe:,.0f}")
    kpi_debtors.configure(text=str(debt))
    kpi_settled.configure(text=str(paid))

    txt_debtors.configure(state="normal")
    txt_debtors.delete("1.0", ctk.END)
    if debtors:
        for d in debtors:
            txt_debtors.insert(ctk.END, f"👤 {d[0]}  ←  متبقي: {d[1]} جنيه\n")
    else:
        txt_debtors.insert(ctk.END, "🎉 لا يوجد متأخرون!")
    txt_debtors.configure(state="disabled")

    txt_pay_log.configure(state="normal")
    txt_pay_log.delete("1.0", ctk.END)
    if logs:
        for l in logs:
            txt_pay_log.insert(ctk.END, f"[{l[2]}]\n  {l[0]}  |  {l[1]} جنيه\n\n")
    else:
        txt_pay_log.insert(ctk.END, "لا توجد عمليات بعد.")
    txt_pay_log.configure(state="disabled")

# ==================== التنقل بين الصفحات ====================

PAGE_TITLES = {
    "students":  "👥  الطلاب",
    "payments":  "💵  الأقساط",
    "reports":   "📊  التقارير",
    "settings":  "⚙️  الإعدادات",
}

def switch_page(page_id):
    global current_page
    current_page = page_id

    for pid, btn in nav_buttons.items():
        if pid == page_id:
            btn.configure(text_color="#f1f5f9", fg_color="#1e2130")
        else:
            btn.configure(text_color="#94a3b8", fg_color="transparent")

    lbl_page_title.configure(text=PAGE_TITLES.get(page_id, ""))

    for pid, pg in pages.items():
        if pid == page_id:
            pg.grid()
        else:
            pg.grid_remove()

    if page_id == "reports":
        update_reports_page()
    if page_id == "payments":
        update_log_box()

# ==================== تطبيق الثيم ====================

def apply_theme(theme_name):
    global current_theme
    current_theme = theme_name
    t = THEMES[theme_name]
    ctk.set_appearance_mode(t["mode"])

    style.configure("Modern.Treeview",
        background=t["tv_bg"], foreground=t["tv_fg"],
        fieldbackground=t["tv_bg"])
    style.configure("Modern.Treeview.Heading",
        background=t["tv_head_bg"], foreground=t["tv_head_fg"])
    table.tag_configure("debtor", foreground=t["danger"])
    table.tag_configure("paid",   foreground=t["paid_color"])

# ==================== تشغيل ====================
entry_search.bind("<KeyRelease>", do_search)
for lbl in ["الكل", "متأخرون", "مسددون"]:
    ctk.CTkRadioButton(filter_frame, text=lbl, variable=filter_var, value=lbl,
                       command=do_search, font=("Arial", 11),
                       text_color="#94a3b8", fg_color="#4f8ef7").pack(side="left", padx=6)

style_btn(btn_bar, "تعديل المحدد", "#f59e0b", "#d97706", open_edit_window, icon="✏️")
style_btn(btn_bar, "حذف المحدد",  "#ef4444", "#dc2626", delete_student_logic, icon="🗑️")

ctk.CTkButton(c_reg, text="💾  حفظ الطالب", fg_color="#22c55e", hover_color="#16a34a",
              font=("Arial", 12, "bold"), height=34, corner_radius=8,
              command=add_student_logic).grid(row=3, column=0, columnspan=2,
                                              padx=10, pady=(8,4), sticky="ew")

ctk.CTkButton(c_ins, text="✅  تسجيل الدفع", fg_color="#4f8ef7", hover_color="#3b82f6",
              font=("Arial", 12, "bold"), height=34, corner_radius=8,
              command=pay_installment_logic).grid(row=2, column=0, columnspan=2,
                                                  padx=10, pady=(8,4), sticky="ew")

# الدالة المخصصة للإغلاق الآمن مع النسخ الاحتياطي تلقائياً
def safe_exit_program():
    create_auto_backup() # ستقوم بحفظ نسخة احتياطية فوراً قبل القفل
    root.destroy()

# ربط زر إغلاق نافذة الويندوز (X) بالدالة الآمنة لضمان النسخ التلقائي
root.protocol("WM_DELETE_WINDOW", safe_exit_program)

# فتح صفحة الطلاب الافتراضية خلف الكواليس
switch_page("students")

# 🚀 تشغيل شاشة تسجيل الدخول أولاً قبل فتح نافذة المعهد الرئيسية
root.after(100, show_login_window)

# استمرار عمل النظام المعتاد
root.mainloop()
