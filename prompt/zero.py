from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# Zero shot prompt :- Directly giving the instructions to the models . This model is given a direct question without proper context or examples.
SYSTEM_PROMPT = "Your name is Jarvis.You are a helpful assistant.you will answer the questions based on your knowledge. If you don't know the answer, just say that you don't know, don't try to make up an answer.You should only answer coding related questions. if user asks anything not related to coding, politely refuse to answer and just say sorry."

response = client.chat.completions.create(
    model="gemini-3-flash-preview",
    messages=[
        {"role" : "system" , "content" : SYSTEM_PROMPT},
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you tell me what is python programming language?"}
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you translate this sentence to French?"}
        {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you create a production grade node js index file with full security and scalibility for a large project?"}
    ]
)

print(response.choices[0].message.content)