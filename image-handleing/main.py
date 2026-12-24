from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

image_url = input(str("Give the public image URL"))
user_query = input(str("Write the query for the image"))

print(f"user query is : {user_query}")
print(f"image_url is : {image_url}")

if not user_query or not image_url:
    print("Both user query and image url is required")
    raise Exception("Both user query and image url is required")

response = client.chat.completions.create(
    model="gemini-3.5-flash-lite",
    messages=[
        {
            "role": "user",
            "content": [
                # {"type" : "text", "text":"Generate a caption for this image"},
                {"type" : "text", "text":user_query},
                {
                    "type" : "image_url",
                    # "image_url": {"url" : "https://images.pexels.com/photos/37174131/pexels-photo-37174131.jpeg"}
                    "image_url": {"url" : image_url}
                }
            ]
        }
    ]
)

print(response.choices[0].message.content)