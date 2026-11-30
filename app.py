from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="ระบบแจ้งเตือนกำหนดส่งงาน", layout="wide")
st.title("📋 ระบบตรวจสอบและแจ้งเตือนกำหนดส่งงาน")

# แถบด้านซ้ายสำหรับอัปโหลดไฟล์
st.sidebar.header("นำเข้าข้อมูล")
uploaded_file = st.sidebar.file_uploader(
    "อัปโหลดไฟล์ Excel หรือ CSV", type=["xlsx", "csv"]
)

if uploaded_file is not None:
  if uploaded_file.name.endswith(".csv"):
    df = pd.read_csv(uploaded_file)
  else:
    df = pd.read_excel(uploaded_file)
else:
  st.info("กำลังแสดงข้อมูลตัวอย่าง (สามารถอัปโหลดไฟล์จริงได้ที่แถบด้านซ้าย)")
  df = pd.DataFrame({
      "ชื่องาน": [
          "ส่งรายงานบทที่ 1",
          "ออกแบบหน้าเว็บ",
          "ทดสอบระบบ",
          "นำเสนอโครงงาน",
      ],
      "ผู้รับผิดชอบ": ["ส้ม", "บีม", "ส้ม", "เอ"],
      "อีเมลผู้รับผิดชอบ": [
          "som@email.com",
          "beam@email.com",
          "som@email.com",
          "a@email.com",
      ],
      "วันกำหนดส่ง": [
          "2026-11-28",
          "2026-11-30",
          "2026-12-02",
          "2026-12-10",
      ],
      "สถานะงาน": ["กำลังทำ", "กำลังทำ", "ยังไม่เริ่ม", "เสร็จแล้ว"],
  })

# คำนวณวันที่และตรวจสอบสถานะการแจ้งเตือน
today = pd.to_datetime(datetime.now().date())
df["วันกำหนดส่ง_dt"] = pd.to_datetime(df["วันกำหนดส่ง"], errors="coerce")


def check_reminder(row):
  if row["สถานะงาน"] == "เสร็จแล้ว":
    return "✅ เสร็จสิ้นแล้ว"
  if pd.isna(row["วันกำหนดส่ง_dt"]):
    return "❓ วันที่ไม่ถูกต้อง"

  days_left = (row["วันกำหนดส่ง_dt"] - today).days
  if days_left < 0:
    return f"🚨 เกินกำหนดส่ง ({abs(days_left)} วัน)"
  elif days_left == 0:
    return "⚠️ ครบกำหนดส่งวันนี้!"
  elif days_left <= 3:
    return f"⏳ ใกล้ถึงกำหนด (เหลือ {days_left} วัน)"
  else:
    return f"🟢 ปกติ (เหลือ {days_left} วัน)"


df["การแจ้งเตือน"] = df.apply(check_reminder, axis=1)

# แสดงตารางรายการงานทั้งหมด
st.subheader("ตารางรายการงานทั้งหมด")
display_cols = [
    "ชื่องาน",
    "ผู้รับผิดชอบ",
    "วันกำหนดส่ง",
    "สถานะงาน",
    "การแจ้งเตือน",
    "อีเมลผู้รับผิดชอบ",
]
st.dataframe(df[display_cols], use_container_width=True)

# แสดงรายการที่ต้องส่งอีเมลแจ้งเตือน
st.subheader("📧 รายการที่ต้องส่งอีเมลแจ้งเตือน")
urgent_tasks = df[df["การแจ้งเตือน"].str.contains("🚨|⚠️|⏳")]

if urgent_tasks.empty:
  st.success("ไม่มีงานที่เร่งด่วนหรือเกินกำหนดส่งในขณะนี้")
else:
  for _, row in urgent_tasks.iterrows():
    with st.expander(
        f"{row['การแจ้งเตือน']} - {row['ชื่องาน']} ({row['ผู้รับผิดชอบ']})"
    ):
      st.write(f"**ถึง:** {row['อีเมลผู้รับผิดชอบ']}")
      st.write(f"**หัวข้อ:** แจ้งเตือนกำหนดส่งงาน: {row['ชื่องาน']}")
      st.text(
          f"เรียน {row['ผู้รับผิดชอบ']}\n\n"
          f"ชื่องาน: {row['ชื่องาน']}\n"
          f"วันกำหนดส่ง: {row['วันกำหนดส่ง']}\n"
          f"สถานะงาน: {row['สถานะงาน']}\n\n"
          "กรุณาตรวจสอบและดำเนินการตามกำหนดเวลา"
      )
