# MediRag

A Retrieval-Augmented Generation (RAG) system for analyzing medical and health reports using AI-powered agents.

## Overview

MediRag is an intelligent health report analysis system that combines document processing, vector embeddings, and multi-agent AI architecture to extract, analyze, and explain medical information from various file formats including PDFs and images.

## Features

- **Multi-Format Support**: Process PDF documents and images (PNG, JPG, JPEG)
- **OCR Capabilities**: Extract text from scanned medical reports using Tesseract OCR
- **Vector Database**: Store and retrieve document embeddings using ChromaDB
- **Multi-Agent Pipeline**: Three specialized AI agents for retrieval, explanation, and verification
- **Interactive Frontend**: Streamlit-based web interface for uploading and analyzing reports
- **Lab Report Parser**: Regex-based extraction of lab test results with reference ranges

## Architecture

### Core Components

1. **Extract Pipeline** (`extract.py`)
   - Document loading from PDFs and images
   - OCR text extraction
   - Text chunking and embedding
   - Vector database storage

2. **RAG Pipeline** (`rag_pipeline.py`)
   - Retriever Agent: Fetches relevant context from vector database
   - Explainer Agent: Generates medical explanations
   - Verifier Agent: Validates accuracy and adds safety disclaimers

3. **Frontend Interface** (`frontend.py`)
   - File upload interface
   - Lab report parsing and visualization
   - CSV export functionality

## Installation

### Prerequisites

- Python 3.8 or higher
- Tesseract OCR engine
- Google API key for Gemini models

### Setup Instructions

1. Clone the repository:
```bash
git clone https://github.com/Chhuanga/MediRag.git
cd MediRag
```

2. Create and activate virtual environment:
```bash
python -m venv env
source env/bin/activate  # On macOS/Linux
# or
env\Scripts\activate  # On Windows
```

3. Install Tesseract OCR:
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Windows
# Download installer from https://github.com/UB-Mannheim/tesseract/wiki
```

4. Install Python dependencies:
```bash
pip install -r requirements.txt
```

5. Configure environment variables:
Create a `.env` file in the project root:
```
GOOGLE_API_KEY=your_google_api_key_here
```

## Usage

### Processing Documents

Run the extraction pipeline to process all files in the `data/` directory:

```bash
python extract.py
```

This will:
- Load all PDF and image files from `data/`
- Extract text using OCR where needed
- Generate embeddings and store in ChromaDB
- Create a persistent vector database in `chroma_db/`

### Running the RAG Pipeline

Query the system with medical questions:

```bash
python rag_pipeline.py
```

Modify the query in the script's `__main__` section to ask different questions.

### Launching the Web Interface

Start the Streamlit frontend:

```bash
streamlit run frontend.py
```

Access the interface at `http://localhost:8501`

## Project Structure

```
healtqa/
├── extract.py              # Document processing and embedding pipeline
├── rag_pipeline.py         # Multi-agent RAG system
├── frontend.py             # Streamlit web interface
├── app.py                  # Application entry point
├── requirements.txt        # Python dependencies
├── data/                   # Input documents directory
├── chroma_db/              # Vector database storage
└── env/                    # Virtual environment
```

## Technology Stack

- **Language Models**: Google Gemini 1.5 Flash
- **Embeddings**: HuggingFace Sentence Transformers (all-MiniLM-L6-v2)
- **Vector Database**: ChromaDB
- **OCR Engine**: Tesseract
- **Framework**: LangChain
- **Frontend**: Streamlit
- **Document Processing**: PyPDF, PDFPlumber, PIL

## Multi-Agent Architecture

The system employs three specialized agents:

1. **Retriever Agent**
   - Searches vector database for relevant context
   - Returns top-k similar document chunks

2. **Explainer Agent**
   - Receives retrieved context and user query
   - Generates medically accurate explanations
   - Uses prompt engineering for clarity

3. **Verifier Agent**
   - Reviews explanations for safety and accuracy
   - Adds appropriate medical disclaimers
   - Ensures responsible information delivery

## Configuration

### Embedding Model

The default embedding model can be changed in both `extract.py` and `rag_pipeline.py`:

```python
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
```

### Chunk Size

Adjust text chunking parameters in `extract.py`:

```python
chunk_size = 500
# Chunks can be modified based on document complexity
```

### LLM Configuration

Modify the language model settings in `rag_pipeline.py`:

```python
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0
)
```

## API Keys

This project requires a Google API key for Gemini models. Obtain one from:
https://makersuite.google.com/app/apikey

## Important Notes

- This system is for educational and research purposes only
- Not intended as a substitute for professional medical advice
- Always consult healthcare professionals for medical decisions
- Ensure HIPAA compliance when processing real patient data

## Dependencies

Key libraries:
- langchain
- langchain-community
- langchain-google-genai
- chromadb
- sentence-transformers
- pytesseract
- pillow
- streamlit
- pdfplumber
- pypdf
- python-dotenv

See `requirements.txt` for complete list.

## Contributing

Contributions are welcome. Please ensure:
- Code follows existing style conventions
- All tests pass before submitting
- Documentation is updated for new features

## License

This project is provided as-is for educational purposes.

## Contact

Repository: https://github.com/Chhuanga/MediRag

## Acknowledgments

Built with LangChain, Google Gemini, and open-source libraries from the AI/ML community.
