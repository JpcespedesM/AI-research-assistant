import os
from dotenv import load_dotenv
from extractor import extract_job_info
from eval import compare_skills
import json

load_dotenv()

def open_json_file(filename):
    with open(f"expected/{filename}.json", "r", encoding="utf-8") as f:
        return json.load(f)

def create_json_file(filename, data):
    with open(f"results/{filename}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

gemini_api_key = os.getenv("GEMINI_API_KEY")
if gemini_api_key is None:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

system_prompt = open("prompts/extract_v1.txt", "r", encoding="utf-8").read()
used_model = "gemini-3.1-flash-lite"

for filename in os.listdir("samples"):
    if filename.endswith(".txt"):
        prompt = open(f"samples/{filename}", "r", encoding="utf-8").read()
        try:
            job_info = extract_job_info(prompt, gemini_api_key, system_prompt, used_model)
            print(f"Extracted job from {filename}:")
            print(job_info)
            required_skills = [skill.name for skill in job_info.required_skills]
            expected_skills = open_json_file(filename[:-4])["required_skills"]
            compared_skills = compare_skills(required_skills, expected_skills)
            print(f"Comparison results for {filename} saved to results/{filename[:-4]}.json")
            create_json_file(filename[:-4], compared_skills)
        except Exception as e:
            print(f"Error extracting job from {filename}: {e}")
