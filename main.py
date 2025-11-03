import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
import config
from functions.get_files_info import call_function


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

#variables assign
contentArgs = sys.argv[1:]
modelname = "gemini-2.0-flash-001"
contentinputList = []
verboseIndicator = False

if not contentArgs:
    print("Error: No prompt provided. Please enter a prompt as a command-line argument.")
    sys.exit(1)

for i in contentArgs:
    if i == "--verbose":
        verboseIndicator = True
    else:
        contentinputList.append(i)

contentinput = " ".join(contentinputList)

#sys.exit()

messages = [
    types.Content(role="user", parts=[types.Part(text=contentinput)]),
]

for i in range(0,19):
    try:
        response = client.models.generate_content(
            model=modelname, contents=messages, config=types.GenerateContentConfig(tools=[config.available_functions],system_instruction=config.system_prompt)
        )
        for i in response.candidates:
            messages.append(i.content)

        if hasattr(response, "function_calls") and response.function_calls:
            function_results = []
            for functions_call_part in response.function_calls:
                func_name = functions_call_part.name
                func_args = functions_call_part.args
                print(f"Calling function: {functions_call_part.name}({functions_call_part.args})")
                resultsFunctionCall = (call_function(functions_call_part, verboseIndicator))
                if not resultsFunctionCall.parts[0].function_response.response:
                    raise Exception("Missing response from function Call")
                else:
                    if verboseIndicator:
                        print(f"-> {resultsFunctionCall.parts[0].function_response.response}")
                function_results.append(resultsFunctionCall.parts[0])
                messages.append(types.Content(
                    role="user",
                    parts=function_results
                        )
                
                )
        else:
            print(response.text)
            break
    except Exception as e:
        print(f"error during loop: {e}")
        break

if verboseIndicator:
    print(f"User prompt: {contentinput}")
    print("Prompt tokens: " + str(response.usage_metadata.prompt_token_count))
    print("Response tokens: " + str(response.usage_metadata.candidates_token_count))