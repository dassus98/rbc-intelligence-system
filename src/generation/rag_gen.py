import sys
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA

# 1. Setup paths and models
CHROMA_PATH = "chroma_db"

print("--- Initializing the RAG Pipeline ---")

# The Embedding Function (Must match what we used to create the DB)
embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

# The Vector Database
db = Chroma(persist_directory=CHROMA_PATH, embedding_function=embedding_function)

# The LLM (The "Mouth") - Running locally via Ollama
llm = Ollama(model="llama3")

# 2. Define the "Prompt Template"
# This tells the AI exactly how to behave.
template = """
You are a senior credit analyst at a top-tier bank. 
Use the following pieces of context (financial filings) to answer the question at the end.
If you don't know the answer, just say that you don't know, don't try to make up an answer.
Keep the answer professional and concise.

Context:
{context}

Question: {question}

Helpful Answer:"""

QA_CHAIN_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template=template,
)

# 3. Create the Retrieval Chain
# "k=5" means "Find the top 5 most relevant chunks"
qa_chain = RetrievalQA.from_chain_type(
    llm,
    retriever=db.as_retriever(search_kwargs={"k": 5}),
    chain_type_kwargs={"prompt": QA_CHAIN_PROMPT},
    return_source_documents=True # We want to see WHICH files it used (Citations)
)

def ask_question(query):
    print(f"\nAnalyzing Query: {query}...")
    result = qa_chain.invoke({"query": query})
    
    print("\n--- ANSWER ---")
    print(result["result"])
    
    print("\n--- SOURCES ---")
    for doc in result["source_documents"]:
        # Splitting path name
        path_parts = doc.metadata['source'].split('/')

        # Finding Ticker (usually 4 levels up from file name)
        # [-1] = file.txt, [-2] = Accession ID, [-3] = 10-K, [-4] = Ticker (AAPL)
        ticker = path_parts[-4]
        accession_number = path_parts[-2]

        # Show accession number and ticker when prompted
        print(f"- {ticker} (Report ID: {accession_number})")

if __name__ == "__main__":
    # Allow running from command line with a question
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        ask_question(question)
    else:
        # Default test question
        ask_question("What are the primary risk factors for Apple?")