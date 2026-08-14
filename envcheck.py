# from dotenv import load_dotenv
# import os

# # Verify if the key is loaded (prints a masked version for security)
# api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")

# if api_key:
#     masked_key = api_key[:4] + "..." + api_key[-4:] if len(api_key) > 8 else "***"
#     print(f"SUCCESS: Google API Key detected! ({masked_key})")
# else:
#     print("ERROR: Google API Key is MISSING or not being read!")

import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

print("API key exists:", bool(api_key))
print(
    "Vertex env:",
    os.getenv("GOOGLE_GENAI_USE_VERTEXAI")
)

client = genai.Client(
    api_key=api_key,
    vertexai=False,
)

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Reply with only the word OK",
)

print(response.text)