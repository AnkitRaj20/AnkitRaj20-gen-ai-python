from fastapi import FastAPI, Body
from ollama  import Client

app = FastAPI()

client = Client(
    host="http://localhost:11434",
) 

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/contact")
def read_contact():
    return {
        "email": "contact@example.com",
        "phone": "+1-234-567-8900",
        "address": "123 Main St, Anytown, USA"
    }

@app.post("/chat")
def chat(
        message: str = Body(..., description="The message to send to the chatbot")
   ):
    response = client.chat(
       model="gemma3:4b",
       messages=[
          { "role" : "user", "content" : message }
       ]
    )

    return {"response": response.message.content}
