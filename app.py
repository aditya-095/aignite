import streamlit as st
import os
from rag_pipeline import build_or_load_faiss
from document_loader import load_and_chunk
from agent import get_response
from utils import get_persist_dir

st.set_page_config(
    page_title="Event Explainer Bot", 
    page_icon="🎉",
    layout="wide"
)

st.title("🎉 Event Management Planning & Operations Explainer Bot")
st.markdown("**RAG-powered informational bot using uploaded event documents**")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar portals
portal = st.sidebar.selectbox(
    "Select Portal", 
    ["Admin Portal", "Organizing Team Portal", "Participant Portal"]
)

persist_dir = get_persist_dir()

# ADMIN PORTAL
if portal == "Admin Portal":
    st.header("📤 Admin: Document Management")
    st.info("💡 Upload event plans, schedules, venue details as PDF/DOCX/TXT")
    
    uploaded_files = st.file_uploader(
        "Upload Documents", 
        accept_multiple_files=True,
        type=['pdf', 'docx', 'txt']
    )
    
    if uploaded_files:
        os.makedirs("./temp_uploads", exist_ok=True)
        chunks = []
        
        col1, col2 = st.columns(2)
        with col1:
            for file in uploaded_files:
                file_path = f"./temp_uploads/{file.name}"
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                chunks.extend(load_and_chunk(file_path))
                st.success(f"✅ Loaded: {file.name}")
        
        with col2:
            if st.button("🔄 Process & Index Documents", type="primary"):
                with st.spinner("Indexing documents with FAISS..."):
                    build_or_load_faiss(chunks)
                st.success(f"✅ Indexed {len(chunks)} chunks!")
                
                # Cleanup
                for file in os.listdir("./temp_uploads"):
                    os.remove(f"./temp_uploads/{file}")
                st.rerun()
    
    if os.listdir(persist_dir):
        if st.button("🗑️ Delete All Documents", type="secondary"):
            for f in os.listdir(persist_dir):
                os.remove(os.path.join(persist_dir, f))
            st.success("🗑️ Cleared all documents!")
            st.rerun()

# CHAT PORTALS
else:
    st.header(f"💬 {portal} Chat Interface")
    
    role_contexts = {
        "Organizing Team Portal": "Ask about roles, responsibilities, schedules, coordination",
        "Participant Portal": "Ask about timings, venue, event flow, instructions"
    }
    
    if role_contexts.get(portal):
        st.info(f"💡 **{portal}**: {role_contexts[portal]}")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about event planning, venue, schedule, roles..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Retrieving from event documents..."):
                response = get_response(prompt, st.session_state.messages)
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
