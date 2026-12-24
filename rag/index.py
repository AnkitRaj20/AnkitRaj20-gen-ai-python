
import os
import time
import uuid
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

# --------------------------------------------------
# 1. Environment configuration
# --------------------------------------------------

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY missing in .env")

if not QDRANT_URL or not COLLECTION_NAME:
    raise ValueError("QDRANT_URL or QDRANT_COLLECTION_NAME missing in .env")

# --------------------------------------------------
# 2. Load PDF
# --------------------------------------------------

pdf_path = Path(__file__).parent / "node.pdf"

if not pdf_path.exists():
    raise FileNotFoundError(f"PDF not found: {pdf_path}")

loader = PyPDFLoader(file_path=str(pdf_path))
docs = loader.load()

print("Total PDF pages:", len(docs))

# --------------------------------------------------
# 3. Split documents into chunks
# --------------------------------------------------

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    length_function=len,
    separators=["\n\n", "\n", " ", ""]
)

chunks = splitter.split_documents(docs)

print("Total chunks generated:", len(chunks))

# --------------------------------------------------
# 4. Initialize Gemini embeddings
# --------------------------------------------------

embeddings_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=GEMINI_API_KEY
)

# --------------------------------------------------
# 5. Connect to Qdrant
# --------------------------------------------------

client = QdrantClient(url=QDRANT_URL)

print("Connected to Qdrant!")

# Get embedding dimensions dynamically
vector_size = len(
    embeddings_model.embed_query("Embedding dimension test")
)

print("Embedding dimensions:", vector_size)

# Create collection if it does not exist
if not client.collection_exists(COLLECTION_NAME):

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=vector_size,
            distance=Distance.COSINE
        )
    )

    print("Qdrant collection created!")

else:
    print("Qdrant collection already exists.")

# --------------------------------------------------
# 6. Initialize vector store
# --------------------------------------------------

vector_store = QdrantVectorStore(
    client=client,
    collection_name=COLLECTION_NAME,
    embedding=embeddings_model
)

# --------------------------------------------------
# 7. Index documents in controlled batches
# --------------------------------------------------

BATCH_SIZE = 20
MAX_RETRIES = 5

for start in range(0, len(chunks), BATCH_SIZE):

    batch = chunks[start:start + BATCH_SIZE]

    ids = [
        str(uuid.uuid5(
            uuid.NAMESPACE_URL,
            f"{pdf_path.resolve()}:{doc.metadata.get('page', '')}:{doc.page_content}"
        ))
        for doc in batch
    ]

    for attempt in range(MAX_RETRIES):

        try:
            vector_store.add_documents(
                documents=batch,
                ids=ids
            )

            print(
                f"Indexed {min(start + len(batch), len(chunks))}"
                f"/{len(chunks)} chunks"
            )

            break

        except Exception as error:

            error_message = str(error)

            is_rate_limit = (
                "429" in error_message
                or "RESOURCE_EXHAUSTED" in error_message
            )

            if not is_rate_limit or attempt == MAX_RETRIES - 1:
                raise

            wait_time = 45 * (2 ** attempt)

            print(
                f"Rate limit reached. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

    # Pause between embedding batches
    if start + BATCH_SIZE < len(chunks):
        time.sleep(2)

# --------------------------------------------------
# 8. Verify indexing
# --------------------------------------------------

collection_info = client.get_collection(COLLECTION_NAME)

print("\nIndexing complete!")
print("Total vectors in Qdrant:", collection_info.points_count)

client.close()
