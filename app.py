import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import datetime

# --- إعدادات الصفحة الأساسية ---
# لازم تكون أول سطر في الكود
st.set_page_config(page_title="Smart Marine Engine Analyzer", page_icon="🚢", layout="wide")

# --- التصميم الأساسي (Header) ---
st.title("🚢 Smart Marine Engine Performance & Fault Predictor")
st.markdown("*Advanced Diagnostics Dashboard*")
st.markdown("---")

# --- القائمة الجانبية (Inputs) ---
with st.sidebar:
    st.header("⚙️ Engine Parameters")
    
    # استخدام قيم افتراضية منطقية وحدود لمنع الأخطاء
    rpm = st.number_input("Engine Speed (RPM)", min_value=0, max_value=10000, value=1500, step=100)
    fuel = st.number_input("Fuel Consumption (L/h)", min_value=1.0, max_value=500.0, value=50.0, step=1.0)
    load = st.slider("Engine Load (%)", min_value=0, max_value=100, value=75)
    
    st.markdown("### 🌡️ Sensor Data")
    temp = st.slider("Temperature (°C)", min_value=20, max_value=150, value=85)
    vibration = st.slider("Vibration (mm/s)", min_value=0.0, max_value=20.0, value=5.2, step=0.1)

# --- الحسابات الهندسية (Logic) المتأمنة ---
try:
    torque = load * 10 
    power = (2 * np.pi * rpm * torque) / 60
    # تجنب خطأ القسمة على صفر
    efficiency = (power / fuel) * 10 if fuel > 0 else 0  
    
    # تحديد حالة المحرك بناءً على الحرارة والاهتزاز (Fault Prediction)
    if temp > 100 or vibration > 12:
        status = "Critical Warning ⚠️"
        status_color = "#ff4b4b" # أحمر
    elif temp > 90 or vibration > 8:
        status = "Needs Maintenance 🛠️"
        status_color = "#ffa500" # برتقالي
    else:
        status = "Healthy ✅"
        status_color = "#00cc66" # أخضر

except Exception as e:
    st.error(f"Error in calculations: {e}")
    power, torque, efficiency = 0, 0, 0
    status, status_color = "Error", "red"

# --- عرض النتائج (Dashboard) ---
# 1. كروت النتائج السريعة (KPIs)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Output Power (kW)", f"{power:.2f}")
col2.metric("Estimated Torque (Nm)", f"{torque:.1f}")
col3.metric("Efficiency Ratio", f"{efficiency:.2f}")
col4.markdown(f"<div style='text-align: center; padding: 10px; border-radius: 5px; background-color: {status_color}20; border: 2px solid {status_color};'><b>Status: {status}</b></div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- تقسيم الشاشة لـ Tabs ---
tab1, tab2 = st.tabs(["📊 Live Monitoring", "📥 Export & Reports"])

with tab1:
    col_chart1, col_chart2 = st.columns(2)
    
    # رسم بياني احترافي للحرارة (Gauge Chart)
    with col_chart1:
        fig_temp = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = temp,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Engine Temperature (°C)"},
            gauge = {
                'axis': {'range': [None, 150]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 90], 'color': "lightgreen"},
                    {'range': [90, 110], 'color': "orange"},
                    {'range': [110, 150], 'color': "red"}],
            }
        ))
        st.plotly_chart(fig_temp, use_container_width=True)
        
    # رسم بياني للاهتزاز
    with col_chart2:
        fig_vib = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = vibration,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Vibration Level (mm/s)"},
            gauge = {
                'axis': {'range': [None, 20]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 8], 'color': "lightgreen"},
                    {'range': [8, 12], 'color': "orange"},
                    {'range': [12, 20], 'color': "red"}],
            }
        ))
        st.plotly_chart(fig_vib, use_container_width=True)

with tab2:
    st.subheader("📄 Generate Engine Report")
    st.write("Click below to download a detailed CSV report of the current engine diagnostics.")
    
    # تجهيز البيانات للتحميل
    report_data = {
        "Timestamp": [datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        "RPM": [rpm],
        "Fuel Consumption (L/h)": [fuel],
        "Load (%)": [load],
        "Temperature (°C)": [temp],
        "Vibration (mm/s)": [vibration],
        "Calculated Power (kW)": [round(power, 2)],
        "Status": [status.replace('⚠️', '').replace('🛠️', '').replace('✅', '').strip()]
    }
    df_report = pd.DataFrame(report_data)
    
    # زرار التحميل
    csv = df_report.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="⬇️ Download Engine Diagnostics Report (CSV)",
        data=csv,
        file_name='engine_report.csv',
        mime='text/csv',
        use_container_width=True
    )