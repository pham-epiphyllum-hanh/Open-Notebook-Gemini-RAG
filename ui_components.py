# ui_components.py
# Chứa các hàm và CSS để tạo giao diện Streamlit.

import streamlit as st
# ĐÃ SỬA: Loại bỏ import khỏi model_manager để tránh lỗi Import Vòng tròn

# Custom CSS theo phong cách tối giản (Material Design / NotebookLM)
def apply_custom_css():
    st.set_page_config(page_title="📖 Open Notebook (Gemini RAG)", layout="wide")
    st.markdown("""
    <style>
    /* 1. Thiết lập Font và màu nền nhẹ */
    .stApp {
        background-color: #ffffff; /* Nền trắng */
        font-family: Roboto, sans-serif;
    }
    /* 2. Style cho Container/Card nổi bật (Giống NotebookLM answer box) */
    .result-card {
        background-color: #f0f4f9; /* Màu nền nhẹ nhàng cho câu trả lời */
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08); /* Bóng đổ nhẹ */
        border-left: 5px solid #1a73e8; /* Màu xanh Google */
        margin-top: 15px;
        margin-bottom: 20px;
    }
    /* 3. Style cho Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1a73e8; /* Màu xanh đậm hơn */
        color: white;
    }
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2 {
        color: white;
    }
    /* 4. Style cho nút bấm */
    .stButton>button {
        border-radius: 8px;
        color: #000;
        font-weight: 500;
        padding: 10px 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    /* 5. Header chính */
    h1 {
        color: #3c4043; /* Màu xám đậm */
        font-weight: 400;
        border-bottom: none;
        padding-bottom: 0;
    }
    /* Style cho message chat */
    .stChatMessage {
        padding: 10px 15px;
        border-radius: 10px;
        margin-bottom: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .stChatMessage:nth-child(even) { /* Màu cho user */
        background-color: #e3f2fd;
        text-align: right;
    }
    .stChatMessage:nth-child(odd) { /* Màu cho assistant */
        background-color: #f9f9f9;
    }
    </style>
    """, unsafe_allow_html=True)

# Hàm vẽ Sidebar
# Hàm này bây giờ nhận thêm create_index_callback làm đối số
def render_sidebar(current_index, storage_dir, data_dir, create_index_callback):
    with st.sidebar:
        st.header("Quản lý Index")
        st.markdown("---")
        
        # Hiển thị trạng thái
        if current_index is None:
            st.error("Trạng thái: Chưa có Index")
        else:
            st.success("Trạng thái: Index Đã Sẵn Sàng")
            
        st.markdown("---")
        st.caption(f"Thư mục Data: `./{data_dir}`")
        st.caption(f"Thư mục Lưu trữ: `./{storage_dir}`")
        
        # Nút Indexing - Gọi lại hàm callback từ app.py
        if st.button("Tạo Index (hoặc Cập nhật)", type="primary"):
            create_index_callback()
        
        st.markdown("---")
        if current_index is not None:
            if st.button("Xóa Lịch sử Chat", type="secondary"):
                st.session_state.messages = []
                st.rerun()
            st.info("💡 Index đã được lưu. Nhấn F5 để tải lại nếu cần.")