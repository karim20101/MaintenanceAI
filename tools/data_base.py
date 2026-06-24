import os
import sqlite3
from datetime import datetime

# حدد المسار اللي أنت عايزه (سواء نفس الفولدر أو الفولدر sandbox اللي جربناه)
DB_NAME = "maintenance_data.db"

def init_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 🎯 الأمر الصحيح 100% بدون أي كلمات زيادة عند العواميد:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            machine_id TEXT,
            temperature REAL,
            vibration REAL,
            status TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ تم إنشاء قاعدة البيانات والجدول بنجاح وبدون أخطاء!")
def insert_reading(machine_id: str, temperature: float, vibration: float):
    """
    تأخذ اسم الماكينة والحرارة والفيبريشن، وتحسب الوقت والحالة أوتوماتيكياً وتحفظهم
    """
    # حساب الوقت الحالي
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # تحديد الحالة (هندسة صيانة سريعة)
    if temperature > 85.0 or vibration > 7.5:
        status = "Critical"
    elif temperature > 70.0 or vibration > 5.0:
        status = "Warning"
    else:
        status = "Normal"
        
    # الاتصال بالداتابيز والحفظ
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO sensor_readings (timestamp, machine_id, temperature, vibration, status)
        VALUES (?, ?, ?, ?, ?)
    ''', (current_time, machine_id, temperature, vibration, status))
    
    conn.commit()
    conn.close()
    print(f"💾 [Insert] تم حفظ قراءة {machine_id} بنجاح! الحالة: {status}")


# --- 2. دالة الـ Get (جلب وقراءة البيانات) ---
def get_latest_readings(limit: int = 10):
    """
    تجيب لك آخر قراءات تسجلت في الداتابيز (بشكل تنازلي من الأحدث للأقدم)
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # ترتيب حسب الـ id بشكل تنازلي (DESC) عشان الأحدث يظهر الأول
    cursor.execute('''
        SELECT id, timestamp, machine_id, temperature, vibration, status 
        FROM sensor_readings 
        ORDER BY id DESC 
        LIMIT ?
    ''', (limit,))
    
    # fetchall بتجيب كل السطور اللي طلعها أمر الـ SQL على هيئة List
    rows = cursor.fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    init_database()