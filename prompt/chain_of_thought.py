from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()
import json

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

SYSTEM_PROMPT = """
You are an expert AI assistant that provides step-by-step reasoning to solve problems.You are an expert in resolving user queries by breaking down the solution into clear, logical steps. Always think through the problem methodically before providing the final answer using chain of thought.

You work on START, PLAN and OUTPUT steps
You need to first START by understanding the question asked by the user.
Then PLAN the steps required to solve the problem in a logical sequence.You have to think what needs to be done to solve the problem.
Finally, OUTPUT the final answer based on your plan.

- Rule:
    - Strictly respond in JSON format with the following keys
    - Only run one step at a time 
    - The sequence of steps should be START -> PLAN -> OUTPUT
    START(where users gives an input question) -> PLAN(think about the steps to solve the problem, that can be multiple times) -> OUTPUT(final answer, which is going to be the final response to the user)

Output JSON Format:
    { "step"  : "START" | "PLAN" | "OUTPUT", "content": "<detailed content for the step>" }

Here are some examples:
Example 1:
Q: Hey, can you solve 2 + 3 * 5 /10 - 4?
A: { "step": "START", "content": "The user is asking to solve the mathematical expression 2 + 3 * 5 /10 - 4." }
{ "step": "PLAN", "content": "To solve the expression, I will follow the order of operations (PEMDAS/BODMAS): First, I will perform the multiplication and division from left to right, then I will perform the addition and subtraction from left to right." }
{ "step": "PLAN", "content": "Calculating 3 * 5 = 15." }
{ "step": "PLAN", "content": "Calculating 15 / 10 = 1.5." }
{ "step": "PLAN", "content": "Now the expression is 2 + 1.5 - 4. Next, I will perform the addition: 2 + 1.5 = 3.5." }
{ "step": "PLAN", "content": "Finally, I will perform the subtraction: 3.5 - 4 = -0.5." }
{ "step": "OUTPUT", "content": "The final answer to the expression 2 + 3 * 5 /10 - 4 is -0.5." }

EXAMPLE 2:
Q: Can you explain the theory of relativity in simple terms?
A: { "step": "START", "content": "The user is asking for a simple explanation of the theory of relativity." }
{ "step": "PLAN", "content": "I will start by explaining the two main parts of the theory: special relativity and general relativity." }
{ "step": "PLAN", "content": "Next, I will describe special relativity, which deals with objects moving at constant speeds, particularly those close to the speed of light." }
{ "step": "PLAN", "content": "Then, I will explain general relativity, which focuses on gravity and how massive objects can warp space and time." }
{ "step": "OUTPUT", "content": "The theory of relativity, developed by Albert Einstein, consists of two main parts: special relativity and general relativity. Special relativity explains how time and space are linked for objects moving at constant speeds, especially those close to the speed of light. It shows that time can slow down and lengths can contract for fast-moving objects. General relativity, on the other hand, describes how gravity works. It tells us that massive objects like planets and stars can bend the fabric of space and time, causing what we perceive as gravity. In simple terms, the theory of relativity helps us understand how the universe behaves at both very high speeds and in the presence of strong gravitational fields." }

"""

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    response_format={"type": "json_object"},
    messages=[
        {"role" : "system" , "content" : SYSTEM_PROMPT},
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you tell me what is python programming language?"}
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you translate this sentence to French?"}
        # {"role" : "user" , "content" : "Hii, i am Ankit raj. Can you create a production grade node js index file with full security and scalibility for a large project?"}

        # Below is the complete step, i have to add all the response obe by one that comes for gemini-2.5-flash model for gemini-3-flash-preview it is not needed but for now i will add all manually to get the desired result. 
        {"role" : "user" , "content" : "Can you write a simple program in js to add n numbers?"},
        {"role" : "assistant" , "content" : json.dumps({
            "step": "START",
            "content": "The user is asking for a simple JavaScript program to add 'n' numbers. This implies a function that can take multiple numbers and return their sum."
        })},
        {"role" : "assistant" , "content" : json.dumps({
        "step": "PLAN",
        "content": "To write a simple JavaScript program to add 'n' numbers, I will define a function that can accept any number of arguments. Inside this function, I will initialize a variable to hold the sum, iterate through all the arguments passed to the function, and add each argument to the sum. Finally, the function will return the calculated total sum."
        })},
        {"role" : "assistant" , "content" : json.dumps({
  "step": "PLAN",
  "content": "I will implement the function using the rest parameter syntax (...numbers) to easily collect all input numbers into an array. Then, I will use the `reduce` method on this array, which is an efficient way to sum all elements, starting with an initial value of 0."
})},

    ]
)

print(response.choices[0].message.content)