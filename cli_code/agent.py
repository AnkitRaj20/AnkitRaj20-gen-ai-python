from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()
import json
import requests
import subprocess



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


def run_command(command: str):
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return {
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def write_file(path: str, content: str):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Successfully wrote {len(content)} characters to {path}"


available_tools = {
    "run_command": run_command,
    "write_file": write_file,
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
    - When the user asks to create any folder or file , first ask the location and when the user answers the result use that result to create the folder or file 

    - Always check the tool output before claiming success. If run_command returns a non-zero returncode or an error in stderr, report the failure or fix and retry. Never say a file was created unless the tool confirmed success.

Output JSON Format:
    { "step" : "START" | "PLAN" | "TOOL" | "OBSERVE" | "OUTPUT", "content": "<detailed content for the step>", "tool": str, "input": str | dict }

Available Tools:
   - write_file(path: str, content: str): Creates or overwrites a file with the given content. Always use this tool to create files (especially HTML/CSS/JS/code). Pass input as {"path": "<file path>", "content": "<full file content>"}.
   - run_command(command: str): Takes a Windows/shell command, executes it, and returns {"returncode", "stdout", "stderr"}. This command can create folders or run commands but does not delete any file. Do NOT use run_command to write multi-line files; use write_file instead.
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
        message_history.append({"role": "user", "content": "Continue to the next step."})
        continue
    if parsed_result.get("step") == "TOOL":
        tool_to_call = parsed_result.get("tool")
        tool_input = parsed_result.get("input")
        print(f"🛠️ 🔥: {tool_to_call} ({tool_input})")
        if isinstance(tool_input, dict):
            tool_response = available_tools[tool_to_call](**tool_input)
        else:
            tool_response = available_tools[tool_to_call](tool_input)
        message_history.append({"role": "user", "content": json.dumps(
            {
                "step" : "OBSERVE",
                "tool" : tool_to_call,
                "output" : tool_response
            }
        )})
        continue

    if parsed_result.get("step") == "PLAN":
        print(f"Thinking 🧠: {parsed_result.get('content')}")
        message_history.append({"role": "user", "content": "Continue to the next step."})
        continue

    if parsed_result.get("step") == "OUTPUT":
        print(f"OUTPUT ✅: {parsed_result.get('content')}")
        break

print(response.choices[0].message.content)