from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.schema import Document
from PIL import Image
import pytesseract
import os

# 1️⃣ Extract text from images using OCR
def extract_text_from_image(image_path):
    """Extract text from PNG/JPG images using OCR"""
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img)
    return text

# 2️⃣ Load documents from PDF or image files
def load_documents(file_path):
    """Load documents from PDF or image files"""
    if file_path.lower().endswith('.pdf'):
        loader = PyPDFLoader(file_path)
        docs = loader.load()
    elif file_path.lower().endswith(('.png', '.jpg', '.jpeg')):
        # Extract text from image
        text = extract_text_from_image(file_path)
        # Create a Document-like object
        docs = [Document(page_content=text, metadata={"source": file_path})]
    else:
        raise ValueError(f"Unsupported file type: {file_path}")
    
    return docs

# 3️⃣ Extract and chunk text from documents
def extract_text_and_chunk(file_path):
    docs = load_documents(file_path)
    
    # Extract text from all documents
    text = ""
    for doc in docs:
        text += doc.page_content
    
    chunk_size = 500
    chunks = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
    return chunks

# 4️⃣ Store chunks in vector database
def store_in_vector_db(chunks):
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = Chroma.from_texts(chunks, embedding_model, persist_directory="chroma_db")
    db.persist()
    print("✅ Data successfully stored in Chroma vector DB!")


def load_all_files(folder_path="data/"):
    """Load all PDF and image files from the folder"""
    files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) 
             if f.endswith(('.pdf', '.png', '.jpg', '.jpeg'))]
    all_chunks = []
    for file in files:
        print(f"📄 Processing {file} ...")
        chunks = extract_text_and_chunk(file)
        all_chunks.extend(chunks)
    store_in_vector_db(all_chunks)

# 5️⃣ Run the pipeline
if __name__ == "__main__":
    load_all_files("data/")
