from dotenv import load_dotenv
from google import genai

# The client gets the API key from the environment variable `GEMINI_API_KEY`.

load_dotenv()
client = genai.Client(
    api_key=None  # Uses the GEMINI_API_KEY environment variable by default
)

response = client.models.generate_content(
    model="gemini-3-flash-preview", contents="Hey There! I am Ankit raj and i am using Gemini API for the first time. What about you? and what can you do?"
)
print(response.text)