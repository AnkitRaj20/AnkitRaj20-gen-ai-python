from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()
import json
import requests



def get_location(city: str):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"  
    response = requests.get(url)
    parsed_data = response.json() # Built-in way to parse JSON in requests

    # Check if 'results' exists (in case the city name is invalid)
    if "results" in parsed_data:
        first_result = parsed_data["results"][0]
        lat = first_result["latitude"]
        lon = first_result["longitude"]
        
        print(f"City: {first_result['name']}, {first_result['country']}")
        print(f"Latitude: {lat}")
        print(f"Longitude: {lon}")
        
        return lat, lon
    else:
        print("City not found.")
        return None, None
    
def get_weather(city):
    lat, lon = get_location(city)
    print(f"Weather API URL: https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m")

    if lat is None or lon is None:
        return "Location not found"
    else:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m"
        response = requests.get(url)
        parsed_data = response.json()

        print(parsed_data["current"]["temperature_2m"])

available_tools = {
    "get_location": get_location,
    "get_weather": get_weather
}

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
You can also call a tool if required from the list of available tools
For every tool call wait for the observe step which is the output from the called tools

- Rule:
    - Strictly respond in JSON format with the following keys
    - Only run one step at a time 
    - The sequence of steps should be START -> PLAN -> OUTPUT
    START(where users gives an input question) -> PLAN(think about the steps to solve the problem, that can be multiple times) -> OUTPUT(final answer, which is going to be the final response to the user)

Output JSON Format:
    { "step"  : "START" | "PLAN" | "TOOL" | "OBSERVE" | "OUTPUT " , "content": "<detailed content for the step>", "tool" : str, "input":str }

Available Tools:
   - get_location(city:str): Takes city name as input string and returns latitude and longitude of the city
   - get_weather(lat,lon): Takes city name as input string and returns current temperature and wind speed of the city
     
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

EXAMPLE 3:
Q: What is the weather of delhi?
A: { "step": "START", "content": "Seems like user is interested in getting weather of delhi in india" }
{ "step": "PLAN", "content": "Lets see if we have any available tool from the list of available tools" }
{ "step": "PLAN", "content": "Great, we have get_location tool and get_weather tool available for this query" }
{ "step": "PLAN", "content": "I need to call get_location tool for delhi as input for city" }
{ "step": "TOOL","tool":"get_location", "input": "delhi" }
{ "step": "OBSERVE","tool":"get_location", "output": "Latitude: 28.65195  and Longitude: 77.23149" }
{ "step": "PLAN", "content": "I need to call get_weather tool for 28.65195 , 77.23149  as input for lat, lon" }
{ "step": "TOOL","tool":"get_weather", "input": "28.65195 , 77.23149" }
{ "step": "OBSERVE","tool":"get_weather", "output": "24.7" }
{ "step": "PLAN", "content": "Great, i got the weather about delhi" }
{ "step": "OUTPUT", "content": "The current tempareture of delhi is 24.7" }

"""
message_history = [{"role" : "system" , "content" : SYSTEM_PROMPT}]
user_query = input("Enter your question: ")
message_history.append({"role" : "user" , "content" : user_query})
print(f"User Question ❓: {message_history}")

while True:
    response = client.chat.completions.create(
        model="gemini-2.5-flash",
        response_format={"type": "json_object"},
        messages=message_history
    )
    raw_result = response.choices[0].message.content
    message_history.append({"role":"assistant", "content": raw_result})
    parsed_result = json.loads(raw_result)

    if parsed_result.get("step") == "START":
        print(f"START 🔥: {parsed_result.get('content')}")
        continue
    if parsed_result.get("step") == "TOOL":
        tool_to_call = parsed_result.get("tool")
        tool_input = parsed_result.get("input")
        print(f"🛠️ 🔥: {tool_to_call} ({tool_input})")
        tool_response = available_tools[tool_to_call](tool_input)
        message_history.append({"role":"developer", "content": json.dumps(
            {
                "step" : "OBSERVE",
                "tool" : tool_to_call,
                "output" : tool_response
            }
        )})
        continue

    if parsed_result.get("step") == "PLAN":
        print(f"Thinking 🧠: {parsed_result.get('content')}")
        continue

    if parsed_result.get("step") == "OUTPUT":
        print(f"OUTPUT ✅: {parsed_result.get('content')}")
        break

print(response.choices[0].message.content)