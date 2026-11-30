from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Skill(BaseModel):
    name: str = Field(description="The name of the skill.")
    description: Optional[str] = Field(description="A brief description of the skill.")

class Job(BaseModel):
    job_title: str = Field(description="The name of the job.")
    enterprise: str = Field(description="The enterprise to which the job belongs.")
    skills: List[Skill] = Field( min_length=1, description="A list of skills required for the job.")
    remote: Optional[bool] = Field(description="Whether the job is remote or not.", default=None)
    seniority: Literal["junior", "mid", "senior", "lead", "not_specified"] = Field(description="The seniority level of the job.")

gemini_api_key = os.getenv("GEMINI_API_KEY")
if gemini_api_key is None:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

retry_options = types.HttpRetryOptions(
    attempts=6,
    initial_delay=1.0,
    exp_base=2.0,
    max_delay=30.0,
    jitter=1.0,
)

client = genai.Client(
    api_key=gemini_api_key,
    http_options=types.HttpOptions(retry_options=retry_options),
)

system_prompt = "Extract the job information from the text. If the information is not present, return not_specified for that field."

for filename in os.listdir("samples"):
    if filename.endswith(".txt"):
        prompt = open(f"samples/{filename}", "r", encoding="utf-8").read()
        try:
            interaction = client.interactions.create(
                model="gemini-3.1-flash-lite",
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": Job.model_json_schema()
                },
                system_instruction=system_prompt,
            )
            job = Job.model_validate_json(interaction.output_text)
            print(f"Extracted job from {filename}:")
            print(job)
        except Exception as e:
            print(f"Error extracting job from {filename}: {e}")
