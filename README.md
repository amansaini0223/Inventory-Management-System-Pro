# 🚀 AI-Enhanced Inventory Management System (Pro)

A professional-grade Inventory Management System developed using **Python**, **MySQL**, and **Data Visualization**. This project is a result of a strategic collaboration between human logic and AI-assisted development.

---

## 💡 Project Philosophy (My Approach)
This system was not built by simple code copying. My goal was to master **AI-Assisted Development**:
1. **Core Logic Design:** I manually designed the database schema, table relationships, and sales calculation logic.
2. **AI Integration:** I utilized AI as a "Co-pilot" to optimize complex SQL queries and integrate automated email triggers.
3. **Deep Learning:** Every AI-generated snippet (like Matplotlib charts or SMTP integration) was analyzed line-by-line and customized to fit my specific business logic (e.g., the Startup Alert feature).

---

## 🔥 Key Features
- **Startup Stock Dashboard:** Immediate low-stock alerts are displayed on the terminal as soon as the system starts (no manual check needed).
- **Automated Email Notifications:** Triggers an automated email to the admin when stock levels fall below a critical threshold (<=5 units).
- **Data Visualization:** Built-in analytics using **Matplotlib** to visualize Top-Selling Products and Stock Distributions.
- **Profit/Loss Tracking:** Advanced reporting that calculates profit per sale based on Cost Price vs. Selling Price.
- **Monthly Business Analysis:** Filter sales data by specific dates or entire months to analyze business performance.
- **Automated Receipt Generation:** Generates a professional `.txt` receipt for every transaction.
- **Auto-ID Correction:** Maintains a clean database by automatically re-sequencing IDs after any record deletion.

---

## 🛠 Tech Stack
- **Language:** Python 3.13
- **Database:** MySQL (Relational Database Management)
- **Libraries:** `mysql-connector-python`, `matplotlib`, `smtplib`
- **Security:** `getpass` for masked password entry.

---

## 🚀 Installation & Setup
1. **Database Configuration:**
   - Create a database named `InventoryDB`.
   - Run the provided SQL schema file to set up the `Products` and `Sales` tables.
2. **Environment Setup:**
   ```bash
   pip install mysql-connector-python matplotlib
3. **App Configuration:**
   - Update your SENDER_EMAIL and App Password in main.py
4. **Run Application:**
   ```bash
   - python main.py
