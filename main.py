import mysql.connector
import smtplib
from email.message import EmailMessage
import getpass
import matplotlib.pyplot as plt
from datetime import datetime, time 
from fpdf import FPDF 

# --- CONFIGURATION ---
SENDER_EMAIL = "write sender email here"
SENDER_PASSWORD = "write sender email password here" 
RECEIVER_EMAIL = "write receiver email here"
ADMIN_PASSWORD = "write admin password here whatever you want"

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="write your mysql password here", 
        database="InventoryDB",
        autocommit=True    
    )

# --- 1. STARTUP DASHBOARD ALERT ---
def startup_stock_check():
    db = None
    try:
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT p_name, stock_qty FROM Products WHERE stock_qty <= 5")
        low_stock_items = cursor.fetchall()
        
        if low_stock_items:
            print("\n" + "!"*50)
            print("       ATTENTION: CRITICAL STOCK ALERTS")
            print("!"*50)
            for item in low_stock_items:
                print(f" -> '{item[0]}' is very low! Only {item[1]} units left.")
            print("!"*50)
        else:
            print("\n[INFO] All stock levels are healthy.")
    except Exception as e:
        print(f"[ERROR] Dashboard check failed: {e}")
    finally:
        if db: db.close()

# --- 2. LOGIN SYSTEM ---
def login():
    print("\n" + "="*45)
    print("       RESTRICTED ACCESS: LOGIN REQUIRED")
    print("="*45)
    attempts = 3
    while attempts > 0:
        password = getpass.getpass("Enter Admin Password: ")
        if password == ADMIN_PASSWORD:
            print("\n[SUCCESS] Welcome, Aman. Access Granted.")
            startup_stock_check()
            return True
        else:
            attempts -= 1
            print(f"[ERROR] Invalid Password! {attempts} attempts left.")
    return False

# --- 3. DATABASE UTILITIES (FIXED FOR RE-ARRANGE) ---
def fix_id_sequence():
    """Removes gaps in IDs and resets them to 1, 2, 3..."""
    db = None
    try:
        db = connect_db()
        cursor = db.cursor()
        # Step 1: Variable set karke IDs ko 1 se naye sire se update karna
        cursor.execute("SET @count = 0;")
        cursor.execute("UPDATE Products SET p_id = (@count := @count + 1);")
        
        # Step 2: Auto Increment ko next available number par set karna
        cursor.execute("SELECT MAX(p_id) FROM Products")
        res = cursor.fetchone()
        max_id = res[0] if res and res[0] else 0
        cursor.execute(f"ALTER TABLE Products AUTO_INCREMENT = {max_id + 1};")
        
        print("[INFO] ID sequence re-arranged successfully.")
    except Exception as e:
        print(f"[ERROR] Sequence fix failed: {e}")
    finally:
        if db: db.close()

# --- 4. AUTOMATION & RECEIPTS ---
def send_low_stock_email(product_name, remaining_stock):
    msg = EmailMessage()
    msg.set_content(f"CRITICAL STOCK ALERT: The item '{product_name}' is running low. Only {remaining_stock} units left.")
    msg['Subject'] = f"Action Required: Low Stock Alert for {product_name}"
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
            smtp.send_message(msg)
        print(f"\n[AUTOMATION] Notification email sent for '{product_name}'.")
    except Exception as e:
        print(f"\n[AUTOMATION ERROR] Could not send email: {e}")

# --- Updated Generate Receipt Function (PDF Version) ---
def generate_receipt(p_name, qty, price, total):
    now = datetime.now()
    dt_string = now.strftime("%d-%m-%Y | %I:%M %p")

    try:
        pdf = FPDF()
        pdf.add_page()
        
        # --- Header ---
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="AI-POWERED INVENTORY SYSTEM", ln=True, align='C')
        
        pdf.set_font("Arial", size=12)
        pdf.ln(5)
        pdf.cell(200, 10, txt=f"Date & Time: {dt_string}", ln=True)
        pdf.cell(200, 10, txt="-------------------------------------------------------------------------", ln=True)
        
        # --- Product Details ---
        pdf.ln(5)
        pdf.cell(100, 10, txt=f"Product Name:", ln=False)
        pdf.cell(100, 10, txt=f"{p_name}", ln=True)
        
        pdf.cell(100, 10, txt=f"Quantity Sold:", ln=False)
        pdf.cell(100, 10, txt=f"{qty}", ln=True)
        
        pdf.cell(100, 10, txt=f"Unit Price:", ln=False)
        pdf.cell(100, 10, txt=f"Rs. {price:.2f}", ln=True)
        
        # --- Total ---
        pdf.ln(5)
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt=f"TOTAL AMOUNT: Rs. {total:.2f}", ln=True)
        
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="-------------------------------------------------------------------------", ln=True)
        
        # --- Signature Section  ---
        pdf.ln(30) 
        pdf.set_font("Arial", 'I', 10)
        
        # Right side mein signature line
        pdf.cell(120) # Khali jagah cursor ko right le jaane ke liye
        pdf.cell(60, 10, txt="_______________________", ln=True, align='C')
        
        pdf.cell(120)
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(60, 10, txt="Authorized Signature", ln=True, align='C')
        
        pdf.ln(10)
        pdf.set_font("Arial", size=10)
        pdf.cell(200, 10, txt="Thank you for shopping with us!", ln=True, align='C')

        # File save (Timestamp ke saath taaki overwrite na ho)
        file_name = f"receipt_{p_name}_{now.strftime('%H%M%S')}.pdf"
        pdf.output(file_name)
        print(f"\n[INFO] PDF Receipt generated: '{file_name}'")
        
    except Exception as e:
        print(f"[ERROR] PDF generation failed: {e}")

# --- 5. INVENTORY CORE FUNCTIONS ---
def view_inventory():
    fix_id_sequence()
    db = None
    try:
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT p_id, p_name, stock_qty, cost_price, price FROM Products")
        records = cursor.fetchall()
        print("\n" + "="*95)
        print(f"{'ID':<5} | {'Product Name':<15} | {'Stock':<8} | {'Cost Price':<12} | {'Sale Price':<12} | {'Status'}")
        print("-" * 95)
        for row in records:
            p_id, name, stock, cost, sale = row
            status = "In Stock" if stock > 5 else "!!! LOW !!!"
            print(f"{p_id:<5} | {name:<15} | {stock:<8} | ₹{cost:<11.2f} | ₹{sale:<11.2f} | {status}")
        print("="*95)
    finally:
        if db: db.close()

def add_product():
    name = input("Enter Product Name: ").strip()
    if not name: return
    db = None
    try:
        db = connect_db()
        cursor = db.cursor(buffered=True) 
        cursor.execute("SELECT p_id, stock_qty FROM Products WHERE p_name = %s", (name,))
        result = cursor.fetchone()
        if result:
            extra_qty = int(input(f"Updating '{name}'. Qty to add: "))
            cursor.execute("UPDATE Products SET stock_qty = stock_qty + %s WHERE p_name = %s", (extra_qty, name))
            print("[SUCCESS] Stock Updated.")
        else:
            cat = input("Category: ")
            cp = float(input("Cost Price: "))
            sp = float(input("Sale Price: "))
            qt = int(input("Initial Stock: "))
            cursor.execute("INSERT INTO Products (p_name, category, cost_price, stock_qty, price) VALUES (%s, %s, %s, %s, %s)", 
                           (name, cat, cp, qt, sp))
            print(f"[SUCCESS] {name} Added.")
            fix_id_sequence()
    finally:
        if db: db.close()

def sell_product():
    db = None
    try:
        p_id = int(input("Enter Product ID to sell: "))
        qty = int(input("Quantity: "))
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT p_name, stock_qty, price, cost_price FROM Products WHERE p_id = %s", (p_id,))
        res = cursor.fetchone()
        
        if res and res[1] >= qty:
            p_name, current_stock, sp, cp = res
            total_bill = sp * qty
            profit = (sp - cp) * qty
            
            cursor.execute("INSERT INTO Sales (p_id, sale_qty, total_amount, profit) VALUES (%s, %s, %s, %s)", 
                           (p_id, qty, total_bill, profit))
            
            new_stock = current_stock - qty
            cursor.execute("UPDATE Products SET stock_qty = %s WHERE p_id = %s", (new_stock, p_id))
            
            print(f"\n[SUCCESS] Sale Recorded.")
            generate_receipt(p_name, qty, sp, total_bill)
            
            if new_stock <= 5:
                send_low_stock_email(p_name, new_stock)
        else:
            print("[FAILED] Out of stock!")
    finally:
        if db: db.close()

# --- 6. REPORTS & ANALYTICS ---
def sales_report():
    db = connect_db()
    cursor = db.cursor()
    print("\n1. Today | 2. By Date | 3. Monthly Analysis")
    mode = input("Select: ")
    condition = "DATE(sale_date) = CURDATE()"
    if mode == '2': condition = f"DATE(sale_date) = '{input('YYYY-MM-DD: ')}'"
    if mode == '3': condition = f"MONTH(sale_date) = '{input('MM: ')}' AND YEAR(sale_date) = '{input('YYYY: ')}'"
    try:
        cursor.execute(f"SELECT COUNT(*), SUM(total_amount), SUM(profit) FROM Sales WHERE {condition}")
        r = cursor.fetchone()
        print(f"\n--- REPORT ---\nTransactions: {r[0]}\nRevenue: ₹{r[1] if r[1] else 0.0:.2f}\nProfit: ₹{r[2] if r[2] else 0.0:.2f}")
    finally: db.close()

def show_charts():
    db = connect_db()
    cursor = db.cursor()
    print("\n1. Top Selling (Pie) | 2. Stock Levels (Bar)")
    mode = input("Select: ")
    try:
        if mode == '1':
            cursor.execute("SELECT P.p_name, SUM(S.sale_qty) FROM Sales S JOIN Products P ON S.p_id = P.p_id GROUP BY P.p_name LIMIT 5")
            data = cursor.fetchall()
            if data:
                plt.pie([r[1] for r in data], labels=[r[0] for r in data], autopct='%1.1f%%')
                plt.title("Top Selling Products")
                plt.show()
        elif mode == '2':
            cursor.execute("SELECT p_name, stock_qty FROM Products LIMIT 10")
            data = cursor.fetchall()
            if data:
                plt.bar([r[0] for r in data], [r[1] for r in data])
                plt.title("Current Stock Levels")
                plt.show()
    finally: db.close()

def clear_all_data():
    if input("\nWIPE ALL DATA? (y/n): ").lower() == 'y':
        db = connect_db(); cursor = db.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        cursor.execute("TRUNCATE TABLE Sales;"); cursor.execute("TRUNCATE TABLE Products;")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        print("[SUCCESS] System Reset Done."); db.close()

# --- MAIN INTERFACE ---
if login():
    while True:
        print("\n" + "="*45)
        print("       INVENTORY MANAGEMENT PRO")
        print("="*45)
        print(" 1. View Inventory")
        print(" 2. Add / Update Products")
        print(" 3. Process Sale (Email + Receipt)")
        print(" 4. Business Reports")
        print(" 5. Remove a Product")
        print(" 6. Visual Analytics (Charts)")
        print(" 7. RESET SYSTEM")
        print(" 8. Exit")
        print("="*45)
        
        choice = input("\nSelect Option (1-8): ")
        if choice == '1': view_inventory()
        elif choice == '2': add_product()
        elif choice == '3': sell_product()
        elif choice == '4': sales_report()
        elif choice == '5':
            # --- FIXED REMOVE AND REARRANGE SECTION ---
            p_id = input("Enter Product ID to remove: ")
            db = None
            try:
                db = connect_db()
                cursor = db.cursor()
                
                # IMPORTANT: Pehle foreign key checks off karo taaki error na aaye
                cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
                
                # Delete the product
                cursor.execute("DELETE FROM Products WHERE p_id = %s", (p_id,))
                
                # Reset foreign key checks
                cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
                
                print(f"[SUCCESS] Product with ID {p_id} removed.")
                
                fix_id_sequence()
                
            except Exception as e:
                print(f"[ERROR] Could not remove product: {e}")
            finally:
                if db: db.close()

        elif choice == '6': show_charts()
        elif choice == '7': clear_all_data()
        elif choice == '8': 
            print("\n" + "="*45)
            print("       THANK YOU! HAVE A GOOD DAY! 👋")
            print("="*45)
            break

