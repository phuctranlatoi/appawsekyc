import base64
import io
import streamlit as st
import requests
import time
from PIL import Image
import pandas as pd
import os
from dotenv import load_dotenv

# Cấu hình giao diện website
st.set_page_config(page_title="Hệ thống eKYC", layout="wide")

# Nạp các giá trị từ file .env vào môi trường hệ thống
load_dotenv()

# Lấy giá trị ra để sử dụng
API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")

def prepare_image_payload(uploaded_file):
    image_bytes = uploaded_file.getvalue()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize((224, 224), Image.BILINEAR)
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=80, optimize=True)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")


def load_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }

    /* Background and text color */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #f8fafc;
    }

    /* Sidebar glassmorphism */
    [data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(15px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Navigation Menu (Radio Buttons Customization) */
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 0.8rem 1rem !important;
        margin-bottom: 0.5rem;
        cursor: pointer;
        transition: all 0.3s ease;
        display: flex;
        align-items: center;
        width: 100%;
    }
    
    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(139, 92, 246, 0.15);
        transform: translateX(6px);
        border-color: rgba(139, 92, 246, 0.4);
    }
    
    /* Hide default radio circle */
    [data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    
    /* Typography for nav items */
    [data-testid="stSidebar"] div[role="radiogroup"] > label p {
        font-weight: 600;
        font-size: 1.05rem;
        color: #e2e8f0;
        margin: 0 !important;
    }
    
    /* Headers with gradient */
    h1 {
        background: linear-gradient(to right, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    h2, h3 {
        color: #f8fafc !important;
        font-weight: 600 !important;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1.2rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(139, 92, 246, 0.3) !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5) !important;
    }

    /* File uploader */
    [data-testid="stFileUploadDropzone"] {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px dashed rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploadDropzone"]:hover {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px dashed rgba(139, 92, 246, 0.5) !important;
    }

    /* Image Display */
    [data-testid="stImage"] img {
        border-radius: 12px !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
    }

    /* Alerts and Info boxes */
    .stAlert {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
    }

    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #38bdf8 !important;
        font-weight: 700 !important;
    }
    
    /* JSON container */
    .stJson {
        background: rgba(0, 0, 0, 0.2) !important;
        border-radius: 8px !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    </style>
    """, unsafe_allow_html=True)

def main():
    load_custom_css()
    st.sidebar.title("Điều hướng")
    page = st.sidebar.radio("Chọn trang", ["Trang chủ", "Hướng dẫn gán nhãn", "Lịch sử dự đoán", "Thông tin nhóm"], label_visibility="collapsed")
    
    # Khởi tạo session state để lưu lịch sử
    if 'history' not in st.session_state:
        st.session_state.history = []
        
    if page == "Trang chủ":
        show_home()
    elif page == "Hướng dẫn gán nhãn":
        show_guide()
    elif page == "Lịch sử dự đoán":
        show_history()
    elif page == "Thông tin nhóm":
        show_team()

def show_home():
    st.title("Hệ thống Định danh Điện tử eKYC")
    st.write("Tải lên hình ảnh giấy tờ tùy thân (CMND/CCCD hoặc Hộ chiếu) để phân loại và kiểm tra tính hợp lệ.")
    
    uploaded_file = st.file_uploader("Chọn ảnh CMND/CCCD hoặc Hộ chiếu...", type=['jpg', 'png', 'jpeg'])
    
    if uploaded_file is not None:
        col1, col2 = st.columns(2)
        
        with col1:
            # Hiển thị ảnh vừa tải lên website
            st.image(uploaded_file, caption='Ảnh đã tải lên', use_container_width=True)
            
        with col2:
            if st.button('Phân tích ngay', use_container_width=True):
                with st.spinner('Đang gửi request lên Azure Cloud...'):
                    start_time = time.time()
                    
                    try:
                        # CHUẨN BỊ DỮ LIỆU GỬI ĐI (REQUEST) theo format endpoint score.py
                        image_b64 = prepare_image_payload(uploaded_file)
                        payload = {"image": image_b64}
                        headers = {
                            "Authorization": f"Bearer {API_KEY}",
                            "Content-Type": "application/json"
                        }
                        
                        # GỬI REQUEST ĐẾN CLOUD
                        if API_URL == "URL_CUA_ENDPOINT_AZURE_ML":
                            st.error("Vui lòng thay thế API_URL trong file app.py bằng link Endpoint thật từ Azure của bạn!")
                            st.stop()
                            
                        response = requests.post(API_URL, json=payload, headers=headers, timeout=30)
                        response_status = response.status_code
                        
                        if response_status != 200:
                            st.error(f"Lỗi kết nối API Cloud! Mã lỗi: {response_status}")
                            st.write("Nội dung phản hồi từ API:")
                            st.code(response.text)
                            return

                        try:
                            result = response.json()
                        except ValueError:
                            st.error("API trả về dữ liệu không phải JSON hoặc phản hồi rỗng.")
                            st.write("Nội dung phản hồi từ API:")
                            st.code(response.text)
                            return
                        
                        end_time = time.time()
                        latency = end_time - start_time
                        
                        st.success("Thành công! Đã nhận kết quả từ Azure.")
                        st.metric(label="Độ trễ (Latency)", value=f"{latency:.2f} giây")
                        
                        # NHẬN KẾT QUẢ VÀ TRỰC QUAN HÓA
                        label = result.get('label', 'Không xác định')
                        st.info(f"Kết quả phân loại: {label}")
                        
                        st.write("Bằng chứng JSON (Raw Response):")
                        st.json(result) # Hiển thị cấu hình JSON để Thầy kiểm tra
                        
                        # Lưu vào lịch sử
                        st.session_state.history.append({
                            "Tên tệp": uploaded_file.name,
                            "Kết quả": label,
                            "Độ trễ": f"{latency:.2f}s",
                            "Thời gian": time.strftime("%H:%M:%S %d/%m/%Y")
                        })
                    except Exception as e:
                        st.error(f"Đã xảy ra lỗi hệ thống: {str(e)}")

def show_guide():
    st.title("Hướng dẫn gán nhãn dữ liệu")
    st.write("Hệ thống nhận diện 3 lớp chính, được huấn luyện qua mạng MobileNetV2.")
    
    st.header("1. Các nhãn phân loại")
    st.write("- CMND/CCCD (ID Card): Các thẻ chứng minh nhân dân hoặc căn cước công dân hợp lệ, ảnh chụp rõ nét.")
    st.write("- Hộ chiếu (Passport): Trang thông tin cá nhân của hộ chiếu.")
    st.write("- Ảnh không hợp lệ (Invalid): Ảnh bị mờ, lóa sáng, hoặc không phải là giấy tờ định danh hợp lệ.")
    
    st.header("2. Kỹ thuật xử lý (Data Augmentation)")
    st.write("Trong quá trình huấn luyện, các kỹ thuật sau đã được áp dụng:")
    st.write("- Xoay ảnh (Rotation)")
    st.write("- Lật ảnh (Flipping)")
    st.write("- Điều chỉnh độ sáng (Brightness adjustment)")
    st.write("Mục đích: Giúp mô hình nhận diện tốt hơn với các điều kiện chụp ảnh thực tế kém chất lượng.")

def show_history():
    st.title("Lịch sử dự đoán")
    
    if len(st.session_state.history) == 0:
        st.info("Chưa có dự đoán nào được thực hiện trong phiên này.")
    else:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df, use_container_width=True)
        
        if st.button("Xóa lịch sử"):
            st.session_state.history = []
            st.rerun()

def show_team():
    st.title("Thông tin nhóm")
    st.write("Đề tài: HỆ THỐNG MLOPS NHẬN DIỆN VÀ PHÂN LOẠI GIẤY TỜ ĐỊNH DANH (eKYC)")
    
    st.header("Thành viên thực hiện")
    st.write("- Phúc: Phát triển mô hình MobileNetV2, thiết lập Azure ML, MLflow.")
    st.write("- Trâm: Xử lý dữ liệu, Data Augmentation, tích hợp API.")
    st.write("- Nhẩn: Đánh giá mô hình, kiểm thử ứng dụng, phát triển giao diện Web.")
    
    st.header("Công nghệ áp dụng")
    st.write("- Mô hình Deep Learning: MobileNetV2 (Transfer Learning & Fine-tuning)")
    st.write("- Nền tảng Cloud: Microsoft Azure")
    st.write("- Tracking & Versioning: MLflow")
    st.write("- Frontend: Streamlit (Python)")

if __name__ == "__main__":
    main()
