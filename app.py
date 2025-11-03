

import streamlit as st
from rag_pipeline import query_pipeline
from extract import extract_text_and_chunk, store_in_vector_db
import os

st.set_page_config(page_title="MediRAG Health Analyzer", layout="wide")

st.title("🩺 MediRAG: AI Health Insight Analyzer")
st.write("Upload your health report or medical PDF to get AI-powered, verified insights.")

# Upload Section
uploaded_file = st.file_uploader("Upload a medical report (PDF)", type=["pdf","png","jpg","jpeg"])

if uploaded_file is not None:
    save_path = os.path.join("data", uploaded_file.name)
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.success(f"✅ {uploaded_file.name} uploaded successfully!")

    if st.button("Process & Store in Vector DB"):
        st.info("Extracting and processing document...")
        chunks = extract_text_and_chunk(save_path)
        store_in_vector_db(chunks)
        st.success("Document successfully stored in ChromaDB!")

# Query Section
st.subheader("💬 Ask a Health-Related Question")
user_query = st.text_input("Example: What does a high fasting blood sugar mean?")

if st.button("Get AI Insight"):
    if not user_query.strip():
        st.warning("Please enter a question.")
    else:
        st.info("Analyzing your question...")
        response = query_pipeline(user_query)
        
        # Display the explanation
        st.success("🤖 AI Explanation:")
        st.write(response["explanation"])
        
        # Display the verification
        st.info("✅ Verification & Safety Check:")
        st.write(response["verification"])
        
        # Add disclaimer
        st.warning("⚠️ **Disclaimer:** This information is for educational purposes only and should not be considered medical advice. Always consult with a qualified healthcare provider.")
