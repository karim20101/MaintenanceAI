import streamlit as st
import os
# استدعاء دالة الـ Insert من ملف الداتابيز بتاعك
# تأكد أن اسم الملف عندك هو data_base.py بالظبط
from .tools.data_base import insert_reading, init_database

# 1. تأمين إنشاء قاعدة البيانات أول ما الموقع يفتح لو مش موجودة
init_database()

# 2. إعدادات شكل الصفحة (العنوان والأيقونة)
st.set_page_config(
    page_title="منظومة صيانة المعدات الذكية", 
    page_icon="🛠️", 
    layout="centered"
)

# 3. عنوان الصفحة والكلام الترحيبي
st.title("📋 لوحة تسجيل جولات الصيانة اليدوية")
st.write("أهلاً بك يا هندسة. يرجى إدخال القياسات الحالية للمعدة بدقة لتسجيلها في النظام:")

st.markdown("---") # خط فاصل للشياكة

# 4. بناء نموذج الإدخال (الـ Form)
with st.form(key="maintenance_form", clear_on_submit=True):
    
    # أ - قائمة خيارات لاختيار المعدة
    machine_id = st.selectbox(
        "🏭 اختر المعدة المستهدفة:",
        ["Motor_01", "Pump_B", "Chiller_03", "Compressor_A"]
    )
    
    # ب - خانة إدخال رقمية لدرجة الحرارة
    temperature = st.number_input(
        "🌡️ درجة الحرارة المقاسة (°C):", 
        min_value=0.0, 
        max_value=150.0, 
        value=45.0, 
        step=0.5
    )
    
    # جـ - خانة إدخال رقمية لمستوى الاهتزاز
    vibration = st.number_input(
        "📳 مستوى الاهتزاز (Vibration mm/s):", 
        min_value=0.0, 
        max_value=25.0, 
        value=1.5, 
        step=0.1
    )
    
    # د - زرار الحفظ والإرسال
    submit_button = st.form_submit_button(label="💾 حفظ القراءة وتشغيل الفحص")

# 5. ماذا يحدث عندما يضغط الفني على زرار الحفظ؟
if submit_button:
    # استدعاء الفانكشن الـ Insert اللي عملناها في ملف الداتابيز
    insert_reading(machine_id, temperature, vibration)
    
    # إظهار رسالة نجاح خضراء على الشاشة للفني
    st.success(f"✅ تم بنجاح حفظ قراءة المعدة ({machine_id}) جوه الداتابيز!")
    
    # 💡 هنا بقى المكان اللي هيربطنا بالـ LangGraph مستقبلاً:
    if temperature > 85.0 or vibration > 7.5:
        st.warning("⚠️ تنبيه: القراءات تخطت الحدود الآمنة! جاري تحضير الـ Agent للتحليل...")
        # هنا هنكتب سطر الـ app.invoke(state) بتاع الـ LangGraph عشان يطير التقرير للميل فوراً