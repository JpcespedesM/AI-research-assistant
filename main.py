import os
from dotenv import load_dotenv
from extractor import extract_job_info

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
if gemini_api_key is None:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")


for filename in os.listdir("samples"):
    if filename.endswith(".txt"):
        prompt = open(f"samples/{filename}", "r", encoding="utf-8").read()
        try:
            job_info = extract_job_info(prompt, gemini_api_key)
            print(f"Extracted job from {filename}:")
            print(job_info)
        except Exception as e:
            print(f"Error extracting job from {filename}: {e}")
