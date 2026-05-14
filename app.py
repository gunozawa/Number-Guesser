import streamlit as st
import pandas as pd
import os
from datetime import datetime

# ตั้งค่าไฟล์เก็บข้อมูล
DB_FILE = "guess_db.csv"

def save_to_csv(data):
    df = pd.DataFrame([data])
    if not os.path.isfile(DB_FILE):
        df.to_csv(DB_FILE, index=False, encoding='utf-8-sig')
    else:
        df.to_csv(DB_FILE, mode='a', index=False, header=False, encoding='utf-8-sig')

def load_history():
    if os.path.isfile(DB_FILE):
        return pd.read_csv(DB_FILE)
    return pd.DataFrame()

# --- Initialize Session State ---
if 'low' not in st.session_state:
    st.session_state.low = 1
if 'high' not in st.session_state:
    st.session_state.high = 9999
if 'count' not in st.session_state:
    st.session_state.count = 0

st.set_page_config(page_title="Number Guesser", layout="centered", page_icon="🎯")

st.title("🎯 ระบบทายเลข")

# ส่วนคำนวณเลขกลาง
current_guess = (st.session_state.low + st.session_state.high) // 2

# --- แผงควบคุมหลัก ---
st.subheader(f"ช่วงที่กำลังค้นหา: {st.session_state.low} — {st.session_state.high}")
st.metric(label="เลขที่แนะนำให้ทาย", value=current_guess)

col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🔽 ต่ำกว่านี้", use_container_width=True):
        st.session_state.high = current_guess - 1
        st.session_state.count += 1
        st.rerun()

with col2:
    if st.button("✅ ถูกต้อง!", type="primary", use_container_width=True):
        save_to_csv({
            "วัน-เวลา": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "เลขที่ตอบถูก": current_guess,
            "ทายไปทั้งหมด (ครั้ง)": st.session_state.count + 1,
            "ช่วงตัวเลข": f"{st.session_state.low}-{st.session_state.high}"
        })
        st.balloons()
        st.success(f"บันทึกสถิติแล้ว! ใช้ไป {st.session_state.count + 1} ครั้ง")
        st.session_state.low, st.session_state.high, st.session_state.count = 1, 9999, 0
        st.rerun()

with col3:
    if st.button("🔼 สูงกว่านี้", use_container_width=True):
        st.session_state.low = current_guess + 1
        st.session_state.count += 1
        st.rerun()

# --- ส่วน Manual Input ---
st.write("---")
with st.expander("🛠 ปรับช่วงตัวเลขเอง (Manual Input)"):
    c1, c2 = st.columns(2)
    with c1:
        manual_low = st.number_input("ปรับค่าต่ำสุดเป็น:", value=st.session_state.low)
    with c2:
        manual_high = st.number_input("ปรับค่าสูงสุดเป็น:", value=st.session_state.high)
    
    if st.button("ยืนยันค่า Manual", use_container_width=True):
        if manual_low < manual_high:
            st.session_state.low = int(manual_low)
            st.session_state.high = int(manual_high)
            st.toast("อัปเดตช่วงตัวเลขแล้ว!")
            st.rerun()
        else:
            st.error("ค่าเริ่มต้นต้องน้อยกว่าค่าสุดท้ายนะพี่!")

# --- ประวัติสถิติและการ Export ---
st.write("---")
st.subheader("📊 ประวัติการทาย (บันทึกถาวร)")
history_df = load_history()

if not history_df.empty:
    # แสดงตาราง
    st.dataframe(history_df.iloc[::-1], use_container_width=True)
    
    # --- ส่วน Export (ลูกพี่ขอมาจัดให้!) ---
    col_ex1, col_ex2 = st.columns(2)
    with col_ex1:
        # แปลง DataFrame เป็น CSV สำหรับดาวน์โหลด
        csv_data = history_df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
        st.download_button(
            label="📥 Download CSV สำหรับ Excel",
            data=csv_data,
            file_name=f"guess_stats_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col_ex2:
        if st.button("🗑 ล้างไฟล์สถิติทั้งหมด", use_container_width=True):
            if os.path.exists(DB_FILE):
                os.remove(DB_FILE)
                st.rerun()
else:
    st.info("ยังไม่มีสถิติถูกบันทึก")

# ปุ่ม Reset หน้าจอ
st.write("")
if st.button("🔄 รีเซ็ตกระดานทายรอบนี้"):
    st.session_state.low, st.session_state.high, st.session_state.count = 1, 9999, 0
    st.rerun()