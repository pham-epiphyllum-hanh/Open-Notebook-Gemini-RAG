# model_manager.py
# Chứa toàn bộ logic về khởi tạo LLM, Indexing, Persistence, và Chat Engine.

import streamlit as st
import os

# Import các thành phần chính từ LlamaIndex
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core import StorageContext, load_index_from_storage 
from llama_index.core.chat_engine import CondenseQuestionChatEngine
from llama_index.core.query_engine import RetrieverQueryEngine

from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.core.llms import ChatMessage, MessageRole

# Cấu hình mô hình Gemini (HẰNG SỐ ĐƯỢC APP.PY TRUY CẬP)
MODEL_LLM = "gemini-2.5-flash"
MODEL_EMBEDDING = "models/text-embedding-004" 
DATA_DIR = "data"
STORAGE_DIR = "storage"
INDEX_KEY = 'rag_index' # <<-- ĐÂY LÀ HẰNG SỐ BỊ THIẾU/XUNG ĐỘT

# --- Khởi tạo các thành phần LLM ---
try:
    llm = GoogleGenAI(model=MODEL_LLM)
    embed_model = GoogleGenAIEmbedding(model_name=MODEL_EMBEDDING)
    Settings.embed_model = embed_model
    Settings.llm = llm 
except Exception as e:
    st.error(f"Lỗi khởi tạo mô hình. Vui lòng kiểm tra biến môi trường GEMINI_API_KEY và cài đặt gói. Chi tiết: {e}")
    st.stop()


# Hàm tải Index từ đĩa cứng
def load_index_from_disk():
    if os.path.exists(STORAGE_DIR) and os.listdir(STORAGE_DIR):
        try:
            storage_context = StorageContext.from_defaults(persist_dir=STORAGE_DIR)
            index = load_index_from_storage(storage_context)
            st.toast("Index đã tải thành công!", icon="✅")
            return index
        except Exception as e:
            st.error(f"Lỗi khi tải Index. Vui lòng xóa thư mục '{STORAGE_DIR}' và tạo lại Index. Chi tiết: {e}")
            return None
    return None

# Hàm tạo Index mới và lưu trữ
def create_and_persist_index():
    with st.spinner("Đang tải, chia nhỏ và lập chỉ mục tài liệu..."):
        try:
            documents = SimpleDirectoryReader(DATA_DIR).load_data()
            if not documents:
                st.error(f"Không tìm thấy tài liệu nào trong thư mục '{DATA_DIR}'. Vui lòng thêm file trước khi tạo Index.")
                return None
            
            # Tạo Index và LƯU LẠI
            index = VectorStoreIndex.from_documents(documents)
            index.storage_context.persist(persist_dir=STORAGE_DIR)
            st.session_state[INDEX_KEY] = index
            
            # Tạo Query Engine cơ bản
            query_engine = RetrieverQueryEngine(retriever=index.as_retriever())
            
            # Tạo Chat Engine
            st.session_state['chat_engine'] = CondenseQuestionChatEngine.from_defaults(
                query_engine=query_engine, 
                llm=llm,
                verbose=True,
            )
            st.success(f"✅ Tạo Index thành công và ĐÃ LƯU! {len(documents)} tài liệu đã được lập chỉ mục.")
            st.balloons()
            return index
        except Exception as e:
            st.error(f"⚠️ Lỗi trong quá trình tạo Index. Chi tiết lỗi: {e}")
            return None

# Hàm khởi tạo Chat Engine cho Index đã tải
def initialize_chat_engine(index):
    # Tạo Query Engine cơ bản
    query_engine = RetrieverQueryEngine(retriever=index.as_retriever())
    
    # Tạo Chat Engine
    st.session_state['chat_engine'] = CondenseQuestionChatEngine.from_defaults(
        query_engine=query_engine, 
        llm=llm,
        verbose=True,
    )
    return st.session_state['chat_engine']