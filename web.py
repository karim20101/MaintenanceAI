import streamlit as st
import sqlite3
from datetime import datetime
import warnings
import os
import sys
import pandas as pd  # 💡 ضفنا باندا عشان نعرض الجدول بشكل شيك جداً
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from dotenv import load_dotenv

# حل مشكلة الـ Import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maintenance.crew import Maintainance 

load_dotenv() # السطر ده بيقرا ملف الـ .env أوتوماتيك
# 1. اربط الـ APIs (اكتب مفاتيحك الحقيقية هنا)
PINECONE_KEY = "YOUR_PINECONE_API_KEY"
OPENAI_KEY = "YOUR_OPENAI_API_KEY"
INDEX_NAME = "n8ntest" # اسم الـ Index اللي رفعنا عليه

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# إعدادات الصفحة
st.set_page_config(page_title="Factory Maintenance", page_icon="🛠️", layout="wide")

# 🧠 تهيئة الذاكرة (Session State)
if "crew_response" not in st.session_state:
    st.session_state.crew_response = ""

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "show_sidebar_chat" not in st.session_state:
    st.session_state.show_sidebar_chat = False

# 💡 متغير جديد للتحكم في عرض البيانات الأخيرة
if "db_response" not in st.session_state:
    st.session_state.db_response = None

# ------------------------------------------------------------------
# 💬 [الشريط الجانبي - Sidebar Chatbot]
# ------------------------------------------------------------------
with st.sidebar:
    st.title("🤖 AI Assistant")
    st.write("Ask me anything about maintenance, tools, or general guides!")
    
    # زرار الـ Toggle الرئيسي لفتح وقفل الشات
    if st.session_state.show_sidebar_chat:
        if st.button("Close Chat Window",  key="btn_close_chat"):
            st.session_state.show_sidebar_chat = False
            st.rerun()
    else:
        if st.button("Open Chat Window",  key="btn_open_chat"):
            st.session_state.show_sidebar_chat = True
            st.rerun()
            
    st.markdown("---")

    # لو الشات مفتوح، اعرض المحادثة والـ Input
    if st.session_state.show_sidebar_chat:
        # زرار إضافي لتصفير المحادثة بالكامل لو حبيت
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
            
        st.markdown("---")
        
        # حاوية لعرض الرسايل السابقة جوه الـ Sidebar
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
        
       

        # صندوق الكتابة
        if user_query := st.chat_input("Type your message here..."):
            st.session_state.chat_history.append({"role": "user", "content": user_query})
            
            history_text = ""
            for msg in st.session_state.chat_history[:-1]:
                history_text += f"{msg['role'].upper()}: {msg['content']}\n"
            
            chat_inputs = {
                'user_query': user_query,
                'chat_history': history_text
            }
      
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    ai_output = Maintainance().chatbot_assistant_crew().kickoff(inputs=chat_inputs)
                    ai_reply = ai_output.raw 
                    st.session_state.chat_history.append({"role": "assistant", "content": ai_reply})
            st.rerun()

# ------------------------------------------------------------------
# 📊 [الصفحة الرئيسية - Dashboard]
# ------------------------------------------------------------------
st.title("📋 Maintenance Rounds Logging Dashboard")

# نموذج إدخال البيانات
with st.form(key="my_form", clear_on_submit=True):
    machine_id = st.selectbox("🏭 Select Machine / Equipment:", ["Motor_01", "Pump_B", "Chiller_03"])
    temperature = st.number_input("🌡️ Temperature (°C):", value=50.0)
    vibration = st.number_input("📳 Vibration Level:", value=2.0)
    
    submit = st.form_submit_button(label="💾 Save Reading & Run Inspection")

# معالجة حفظ البيانات وتشغيل الـ Crew الرئيسي
if submit:
    try:
        conn = sqlite3.connect("maintenance_data.db")
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT, machine_id TEXT, temperature REAL, vibration REAL, status TEXT
            )
        ''')
        
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        status = "Critical" if temperature > 85 else "Normal"

       
            
        cursor.execute('''
            INSERT INTO sensor_readings (timestamp, machine_id, temperature, vibration, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (current_time, machine_id, temperature, vibration, status))
        
        conn.commit()
        conn.close()
        
        st.success(f"✅ Success! {machine_id} reading has been saved to the database successfully!")
        
        # تصفير عرض القراءات السابقة لأن الفني لسه باعت قراءة جديدة تطلع تقريرها
        st.session_state.db_response = None
            
        inputs = {
            'machine_id': machine_id,
            'temperature': str(temperature),
            'vibration': str(vibration),
            'timestamp': current_time,
            
        }
        
        with st.spinner("🔄 Agents are analyzing the manual and generating the technical report..."):
            crew_output = Maintainance().main_maintenance_crew().kickoff(inputs=inputs)
            st.session_state.crew_response = crew_output.raw
            st.rerun()
            
    except Exception as e:
        st.error(f"❌ Error occurred: {e}")

st.markdown("---")

# 🛠️ [قسم التحكم في العرض - الأزرار الجديدة]
col1, col2 = st.columns(2)

with col1:
    # زرار جلب آخر 5 قراءات من الداتابيز
    if st.button("📊 Get Latest Database Readings", use_container_width=True):
        try:
            conn = sqlite3.connect("maintenance_data.db")
            # بنجيب آخر 5 قراءات مسجلة مرتبة من الأحدث للأقدم
            query = "SELECT timestamp, machine_id, temperature, vibration, status FROM sensor_readings ORDER BY id DESC LIMIT 10"
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if not df.empty:
                st.session_state.db_response = df
                st.session_state.crew_response = "" # بنخفي تقرير الأجنت عشان نعرض الجدول مكانه
            else:
                st.warning("📭 The database is currently empty. No readings found!")
            st.rerun()
        except Exception as e:
            st.error(f"❌ Failed to fetch data: {e}")

with col2:
    # زرار الـ Clear المعدل ليمسح التقرير والجدول معاً
    if st.button("🗑️ Clear Display & Reset Page", use_container_width=True):
        st.session_state.crew_response = ""
        st.session_state.db_response = None
        st.rerun()

st.markdown("---")

# 📥 [المساحة المشتركة لعرض النتائج]

# 1. عرض تقرير الأجنت لو كان موجود
if st.session_state.crew_response:
    st.subheader("🤖 Technical Report Generated by Crew:")
    st.info(st.session_state.crew_response)

# 2. عرض جدول آخر القراءات لو الفني ضغط على الزرار
elif st.session_state.db_response is not None:
    st.subheader("📊 Last 5 Logged Sensor Readings:")
    # بنعرض الجدول بشكل تفاعلي جميل ومريح للعين
    st.dataframe(st.session_state.db_response, use_container_width=True, hide_index=True)