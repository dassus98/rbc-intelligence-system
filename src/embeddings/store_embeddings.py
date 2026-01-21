import os
import shutil
from langchain_community.document_loaders import DirectoryLoader, BSHTMLLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma

# Paths
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
CHROMA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "chroma_db")

# DISABLE CHROMA TELEMETRY
os.environ["ANONYMIZED_TELEMETRY"] = "False"

def create_vector_db():
    print(f"--- Loading documents from {DATA_PATH} ---")
    
    # 1. Load the Data
    # We use BSHTMLLoader to parse the HTML 10-K files into clean text
    # UPDATE THESE IMPORTS AT THE TOP
    from langchain_community.document_loaders import DirectoryLoader, TextLoader 
    
    loader = DirectoryLoader(
        DATA_PATH,
        glob="**/*.txt",      # Changed to .txt
        loader_cls=TextLoader, # Changed to TextLoader
        show_progress=True
    )
    documents = loader.load()
    print(f"Loaded {len(documents)} documents.")

    # 2. Split the Text (Chunking)
    # 1000 chars is roughly a paragraph. 100 char overlap prevents cutting sentences in half.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        length_function=len,
        add_start_index=True,
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Split {len(documents)} documents into {len(chunks)} chunks.")

    # 3. Embed and Store (The "Brain")
    # We use a standard open-source model (HuggingFace)
    print("--- Creating embeddings (this may take a minute) ---")
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

    # Clear old DB if it exists (for fresh start)
    if os.path.exists(CHROMA_PATH):
        shutil.rmtree(CHROMA_PATH)

    # Create the Vector Store
    Chroma.from_documents(
        documents=chunks, 
        embedding=embedding_function, 
        persist_directory=CHROMA_PATH
    )
    print(f"--- Vector Database created at {CHROMA_PATH} ---")

if __name__ == "__main__":
    create_vector_db()