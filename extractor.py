from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Skill(BaseModel):
    name: str = Field(description="The name of the skill.")

class Job(BaseModel):
    job_title: str = Field(description="The name of the job.")
    enterprise: str = Field(description="The enterprise to which the job belongs.")
    required_skills: List[Skill] = Field(description="A list of skills required for the job.")
    nice_to_have: List[Skill] = Field(description="exclusively technologies, tools, or knowledge that the offer explicitly identifies as desirable, preferred, or an added advantage.", default_factory=list)
    remote: Optional[bool] = Field(description="Whether the job is remote or not.", default=None)
    seniority: Literal["junior", "mid", "senior", "lead", "not_specified"] = Field(description="The seniority level of the job.")


retry_options = types.HttpRetryOptions(
    attempts=6,
    initial_delay=1.0,
    exp_base=2.0,
    max_delay=30.0,
    jitter=1.0,
)


def extract_job_info(job_description: str, gemini_api_key: str, system_prompt: str, used_model: str) -> Job:
    client = genai.Client(
    api_key=gemini_api_key,
    http_options=types.HttpOptions(retry_options=retry_options),
)

    interaction = client.interactions.create(
        model=used_model,
        input=job_description,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": Job.model_json_schema()
        },
        system_instruction=system_prompt,
    )
    job = Job.model_validate_json(interaction.output_text)
    return job
