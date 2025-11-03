from dotenv import load_dotenv
load_dotenv()
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import RetrievalQA

embedding_model=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

db=Chroma(persist_directory="./chroma_db",embedding_function=embedding_model)
retriever=db.as_retriever()

llm=ChatGoogleGenerativeAI(model="gemini-2.5-flash",temperature=0)

def retriever_agent(query):
    context_docs=retriever.get_relevant_documents(query)
    return context_docs

def explainer_agent(context,query):
    prompt=f"""You are a medical explainer bot. Using the context below, explain the answer to this query in simple medically accurate terms
    Context:
     {context}
    Query:
    {query}
    Answer:
     """
    return llm.invoke(prompt)

def verifier_agent(explanation):
    explanation_text=explanation.content if hasattr(explanation,'content') else explanation
    prompt = f"""
    You are a verifier agent. Review the explanation below for medical safety and accuracy.
    If needed, add disclaimers like "This is not a substitute for medical advice."

    Explanation:
    {explanation_text}

    Final Answer:
    """
    return llm.invoke(prompt)

def query_pipeline(query):
    # Step 1: Retrieve context
    context_docs = retriever_agent(query)
    context = "\n".join([doc.page_content for doc in context_docs])

    # Step 2: Generate Explanation
    explanation = explainer_agent(context, query)

    # Step 3: Verify and Finalize
    verified_answer = verifier_agent(explanation)

    return verified_answer
if __name__ == "__main__":
    response = query_pipeline(query)
    print("\n✅ Final Verified Response:\n", response.content)
