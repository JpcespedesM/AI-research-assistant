import os
from dotenv import load_dotenv
from extractor import extract_job_info

load_dotenv()

for filename in os.listdir("samples"):
    if filename.endswith(".txt"):
        prompt = open(f"samples/{filename}", "r", encoding="utf-8").read()
        try:
            job_info = extract_job_info(prompt)
            print(f"Extracted job from {filename}:")
            print(job_info)
        except Exception as e:
            print(f"Error extracting job from {filename}: {e}")
