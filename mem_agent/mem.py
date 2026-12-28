import os
from dotenv import load_dotenv
from mem0 import Memory
from openai import OpenAI
import json
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

config = {
    "version": "v1.1",
    "embedder": {
        "provider": "gemini",
        "config": {
            "api_key": GEMINI_API_KEY,
            "model": "models/gemini-embedding-001",
            "embedding_dims": 768,
        },
    }, 
    "llm": {
        "provider": "gemini",
        "config": {
            "api_key": GEMINI_API_KEY,
            "model": "gemini-3.5-flash-lite",
        },
    },
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "embedding_model_dims": 768,
        },
    },
}

mem_client = Memory.from_config(config)

client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

while True:
    user_input = input("> Ask something : ")

    search_memory = mem_client.search(
        filters={
            "user_id" : "ankit"
        },
        query=user_input
    )

    # print("search_memory>>>>>",search_memory)

    memories = [f"ID: {mem['id']}\nMemory: {mem['memory']}" for mem in search_memory['results'] ]

    SYSTEM_PROMPT= f"""
        Here is the context of the user
        {json.dumps(memories)}
    """

    response = client.chat.completions.create(
        model="gemini-3.5-flash-lite",
        messages=[
            {"role" : "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ],
    )

    ai_response = response.choices[0].message.content
    print(f"\nAI: {ai_response}\n")

    mem_client.add(
        user_id="ankit",
        messages=[
            {"role": "user", "content": user_input},
            {"role": "assistant", "content": ai_response},
        ],
    )

    print("Memory has been saved...")
