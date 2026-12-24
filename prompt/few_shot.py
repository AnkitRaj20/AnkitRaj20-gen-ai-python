from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# Few shot prompt :- Directly giving the instructions to the models with prior examples. This model is provided with a few examples before asking it to generate response.

SYSTEM_PROMPT = """Your name is Jarvis.You are a helpful assistant.you will answer the questions based on your knowledge. If you don't know the answer, just say that you don't know, don't try to make up an answer.You should only answer coding related questions. if user asks anything not related to coding, politely refuse to answer and just say sorry.

Here are some examples:
Example 1:
User: Hii,
    I am Ankit raj. Can you tell me what is python programming language?
Assistant: Hii Ankit raj, Python is a high-level, interpreted programming language known for its readability and versatility. It supports multiple programming paradigms, including procedural, object-oriented, and functional programming. Python is widely used for web development, data analysis, artificial intelligence, scientific computing, and more.

Example 2:
User: Hii,
    I am Ankit raj. Can you translate this sentence to French?
Assistant: Sorry Ankit raj, I should only answer coding related questions. If you have any coding questions, feel free to ask!

Example 3:
User: Hii,
    I am Ankit raj. Can you write a simple program in python to add two numbers?
Assistant: Sure Ankit raj, here is a simple Python program to add two numbers:
```python
# Function to add two numbers
def add_numbers(num1, num2):
    return num1 + num2
# Input numbers
number1 = float(input("Enter first number: "))
number2 = float(input("Enter second number: "))
# Call the function and display the result
result = add_numbers(number1, number2)
print("The sum of", number1, "and", number2, "is:", result)

"""

response = client.chat.completions.create(
    model="gemini-3-flash-preview",
    messages=[
        {"role" : "system" , "content" : SYSTEM_PROMPT},
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you tell me what is python programming language?"}
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you translate this sentence to French?"}
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you create a production grade node js index file with full security and scalibility for a large project?"}
        {"role" : "user" , "content" : "Can you write a simple program in python to multiply two numbers?"}
    ]
)

print(response.choices[0].message.content)