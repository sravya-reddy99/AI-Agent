import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from functions.call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("API Key Not Found!")

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
# Now we can access `args.user_prompt`
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

def main():
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    client = genai.Client(api_key=api_key)
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")
    generate_content(client, messages, args.verbose)

def generate_content(client, messages, verbose):
    available_functions = types.Tool(
    function_declarations=[schema_get_files_info, schema_get_file_content, schema_write_file, schema_run_python_file],
)
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),
        )
        if verbose:
            if response.usage_metadata:
                print("Prompt tokens:", response.usage_metadata.prompt_token_count)
                print("Response tokens:", response.usage_metadata.candidates_token_count)
            else:
                raise RuntimeError("Usage Metadata is not available!")
        
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        calls = response.function_calls
        function_results = []
        if calls:
            for function_call in calls:
                function_call_result = call_function(function_call,verbose)
                if not function_call_result:
                    raise RuntimeError("No content returned")
                elif not function_call_result.parts:
                    raise RuntimeError("No parts in function_call_result")
                elif not function_call_result.parts[0].function_response:
                    raise RuntimeError("Function Response is None")
                elif not function_call_result.parts[0].function_response.response: 
                    raise RuntimeError("function_response.response is None")
                else:
                    function_results.append(function_call_result.parts[0])
                    if verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))
        else:
            print("Response:")
            print(response.text)
            return
    print("Error: Reached maximum number of iterations without a final response.")
    sys.exit(1)

    
if __name__ == "__main__":
    main()
