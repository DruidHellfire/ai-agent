import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_functions import available_functions, call_function


parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    print("Error: GEMINI_API_KEY not found in environment variables.")
client = genai.Client(api_key=api_key)
messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]

for _ in range(20):
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
        )
    )

    if usage_metadata := response.usage_metadata:
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {usage_metadata.prompt_token_count}")
            print(f"Response tokens: {usage_metadata.candidates_token_count}")

    for candidate in response.candidates:
        messages.append(candidate.content)

    if not response.function_calls:
        print(f"Final response:\n{response.text}")
        break

    function_responses = []
    for function_call in response.function_calls:
        result = call_function(function_call, verbose=args.verbose)
        function_responses.append(result.parts[0])

    messages.append(types.Content(role="user", parts=function_responses))
else:
    print("Error: maximum iterations reached without a final response.")
    raise SystemExit(1)
