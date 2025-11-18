# app.py
# File chính (Main Entry Point) để khởi chạy ứng dụng Open Notebook.

import streamlit as st
import os

# Import các module (chỉ import module, không import hàm)
import model_manager as mm
import ui_components as ui 

from llama_index.core.llms import ChatMessage, MessageRole

# --- Khởi tạo và Cấu hình Ứng dụng ---

# Áp dụng CSS và cấu hình trang
ui.apply_custom_css()

st.title("📖 Open Notebook Cấu hình Gemini")
st.markdown("Một nền tảng tóm tắt và truy vấn tài liệu cá nhân sử dụng mô hình Gemini.")
st.markdown("---")


# LOGIC TẢI INDEX:
# Tải Index từ đĩa cứng (nếu tồn tại) vào session state
if mm.INDEX_KEY not in st.session_state:
    st.session_state[mm.INDEX_KEY] = mm.load_index_from_disk()
    
# Lấy Index hiện tại để kiểm tra trạng thái
current_index = st.session_state.get(mm.INDEX_KEY)

# Khởi tạo lịch sử chat nếu chưa tồn tại
if "messages" not in st.session_state:
    st.session_state.messages = [
        ChatMessage(
            role=MessageRole.ASSISTANT, 
            content="Chào bạn! Tôi là trợ lý AI RAG của bạn. Hãy tạo Index tài liệu để bắt đầu trò chuyện nhé!"
        )
    ]

# Khởi tạo Chat Engine nếu Index đã được tải nhưng Engine chưa có
if current_index and 'chat_engine' not in st.session_state:
    mm.initialize_chat_engine(current_index)
    
# Render Sidebar (gọi hàm vẽ từ ui_components.py)
ui.render_sidebar(
    current_index, 
    mm.STORAGE_DIR, 
    mm.DATA_DIR, 
    mm.create_and_persist_index # Hàm callback
)


# --- Khung Chat Chính ---
st.header("Trò chuyện cùng Tài liệu")

# 1. Hiển thị lịch sử chat
for message in st.session_state.messages:
    with st.chat_message(message.role.value):
        st.markdown(message.content)

# 2. Xử lý input từ người dùng
if prompt := st.chat_input("Hỏi tôi bất cứ điều gì về tài liệu của bạn..."):
    # Chỉ xử lý nếu Index đã sẵn sàng
    chat_engine = st.session_state.get('chat_engine')
    
    if chat_engine:
        
        # Thêm tin nhắn của người dùng vào lịch sử
        st.session_state.messages.append(ChatMessage(role=MessageRole.USER, content=prompt))
        with st.chat_message(MessageRole.USER.value):
            st.markdown(prompt)

        # Gửi tin nhắn đến Chat Engine và hiển thị phản hồi
        with st.chat_message(MessageRole.ASSISTANT.value):
            with st.spinner("✨ Gemini đang trả lời..."):
                # Sử dụng Chat Engine để duy trì ngữ cảnh
                response = chat_engine.stream_chat(prompt)
                full_response = "".join(response.response_gen)
                st.markdown(full_response)
                
        # Thêm tin nhắn của trợ lý vào lịch sử
        st.session_state.messages.append(ChatMessage(role=MessageRole.ASSISTANT, content=full_response))

    else:
        st.warning("Vui lòng tạo Index trước khi bắt đầu trò chuyện!")