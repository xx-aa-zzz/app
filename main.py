import sqlite3
from datetime import datetime

class Customer:
    def __init__(self, id, name, email, phone, registration_date):
        self.id = id
        self.name = name
        self.email = email
        self.phone = phone
        self.registration_date = registration_date

class CustomerManagementSystem:
    def __init__(self, db_name='customers.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            registration_date TEXT NOT NULL
        )
        ''')
        self.conn.commit()

    def add_customer(self, name, email, phone):
        registration_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            self.cursor.execute('''
            INSERT INTO customers (name, email, phone, registration_date)
            VALUES (?, ?, ?, ?)
            ''', (name, email, phone, registration_date))
            self.conn.commit()
            print(f"تم إضافة الزبون {name} بنجاح!")
        except sqlite3.IntegrityError:
            print("خطأ: البريد الإلكتروني موجود بالفعل.")

    def display_customers(self):
        self.cursor.execute("SELECT * FROM customers")
        customers = self.cursor.fetchall()
        if not customers:
            print("لا يوجد زبائن حاليًا.")
        else:
            print("قائمة الزبائن:")
            for customer in customers:
                print(f"معرف: {customer[0]}, الاسم: {customer[1]}, البريد الإلكتروني: {customer[2]}, رقم الهاتف: {customer[3]}, تاريخ التسجيل: {customer[4]}")

    def search_customer(self, keyword):
        self.cursor.execute('''
        SELECT * FROM customers 
        WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
        ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        results = self.cursor.fetchall()
        if results:
            print("نتائج البحث:")
            for customer in results:
                print(f"معرف: {customer[0]}, الاسم: {customer[1]}, البريد الإلكتروني: {customer[2]}, رقم الهاتف: {customer[3]}, تاريخ التسجيل: {customer[4]}")
        else:
            print("لم يتم العثور على نتائج.")

    def update_customer(self, id, name, email, phone):
        try:
            self.cursor.execute('''
            UPDATE customers 
            SET name = ?, email = ?, phone = ?
            WHERE id = ?
            ''', (name, email, phone, id))
            self.conn.commit()
            if self.cursor.rowcount > 0:
                print(f"تم تحديث معلومات الزبون بنجاح!")
            else:
                print("لم يتم العثور على الزبون.")
        except sqlite3.IntegrityError:
            print("خطأ: البريد الإلكتروني موجود بالفعل.")

    def delete_customer(self, id):
        self.cursor.execute("DELETE FROM customers WHERE id = ?", (id,))
        self.conn.commit()
        if self.cursor.rowcount > 0:
            print("تم حذف الزبون بنجاح!")
        else:
            print("لم يتم العثور على الزبون.")

    def close_connection(self):
        self.conn.close()

def main():
    system = CustomerManagementSystem()
    
    while True:
        print("\n--- نظام إدارة معلومات الزبائن المتطور ---")
        print("1. إضافة زبون جديد")
        print("2. عرض جميع الزبائن")
        print("3. البحث عن زبون")
        print("4. تحديث معلومات زبون")
        print("5. حذف زبون")
        print("6. الخروج")
        
        choice = input("الرجاء اختيار رقم العملية: ")
        
        if choice == '1':
            name = input("أدخل اسم الزبون: ")
            email = input("أدخل البريد الإلكتروني للزبون: ")
            phone = input("أدخل رقم هاتف الزبون: ")
            system.add_customer(name, email, phone)
        elif choice == '2':
            system.display_customers()
        elif choice == '3':
            keyword = input("أدخل كلمة البحث (الاسم أو البريد الإلكتروني أو رقم الهاتف): ")
            system.search_customer(keyword)
        elif choice == '4':
            id = int(input("أدخل معرف الزبون: "))
            name = input("أدخل الاسم الجديد: ")
            email = input("أدخل البريد الإلكتروني الجديد: ")
            phone = input("أدخل رقم الهاتف الجديد: ")
            system.update_customer(id, name, email, phone)
        elif choice == '5':
            id = int(input("أدخل معرف الزبون المراد حذفه: "))
            system.delete_customer(id)
        elif choice == '6':
            system.close_connection()
            print("شكرًا لاستخدامك التطبيق. مع السلامة!")
            break
        else:
            print("اختيار غير صحيح. الرجاء المحاولة مرة أخرى.")

if __name__ == "__main__":
    main()
