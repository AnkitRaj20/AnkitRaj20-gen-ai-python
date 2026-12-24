import os
from dotenv import load_dotenv
load_dotenv()
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

from openai import OpenAI

# --------------------------------------------------
# 1. Environment configuration
# --------------------------------------------------


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY missing in .env")

if not QDRANT_URL or not COLLECTION_NAME:
    raise ValueError("QDRANT_URL or QDRANT_COLLECTION_NAME missing in .env")


embeddings_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=GEMINI_API_KEY
)

client = QdrantClient(url=QDRANT_URL)


vector_db = QdrantVectorStore(
    client=client,
    collection_name=COLLECTION_NAME,
    embedding=embeddings_model
)


def process_query(user_query:str):
    print("user_query is : ", user_query)
    # Relevant chunks from the vector db
    search_results=vector_db.similarity_search(query=user_query)
    
    context = "\n\n\n".join([f"Page Content: {result.page_content}\nPage number:{result.metadata['page_label']}\nFile Location:{result.metadata['source']}" for result in search_results])

    SYSTEM_PROMPT=f"""
    You are a helpful AI assistant who answers user query based on the available context retrieved from a PDF file along with page_contents and page number.

    You should only answer the user based on the following context and navigate the user to open  the right page number to know more. Also by understanding that concept explain that in very simple terms to the user

    Context:{context}
    """

    client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

    response = client.chat.completions.create(
    model="gemini-3.5-flash-lite",
    messages=[
        {"role" : "system", "content": SYSTEM_PROMPT},
        {"role":"user", "content":user_query}
    ])
    print(f"🤖: {response.choices[0].message.content}")

    return response.choices[0].message.content

