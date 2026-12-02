import json

from google import genai
from google.genai import types
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional, Tuple

from synonyms import canonicalize

class Skill(BaseModel):
    name: str = Field(description="The name of the skill.")

    @field_validator("name")
    @classmethod
    def use_canonical_name(cls, value):
        return canonicalize(value)

class Job(BaseModel):
    job_title: str = Field(description="The name of the job.")
    enterprise: str = Field(description="The enterprise to which the job belongs.")
    required_skills: List[Skill] = Field(description="A list of skills required for the job.")
    nice_to_have: List[Skill] = Field(description="exclusively technologies, tools, or knowledge that the offer explicitly identifies as desirable, preferred, or an added advantage.", default_factory=list)
    remote: Optional[bool] = Field(description="Whether the job is remote or not.", default=None)
    seniority: Literal["junior", "mid", "senior", "lead", "not_specified"] = Field(description="The seniority level of the job.")

    @field_validator("required_skills", "nice_to_have")
    @classmethod
    def remove_duplicates(cls, skills):
        unique = {}
        for skill in skills:
            unique.setdefault(skill.name.lower(), skill)
        return list(unique.values())


retry_options = types.HttpRetryOptions(
    attempts=6,
    initial_delay=1.0,
    exp_base=2.0,
    max_delay=30.0,
    jitter=1.0,
)


def parse_response(output_text: str) -> Tuple[Job, List[str], dict]:
    """Return the validated job, the skill names exactly as the model wrote them
    and the whole response before validation changed anything."""
    job = Job.model_validate_json(output_text)
    data = json.loads(output_text)
    raw_skills = [
        skill["name"]
        for field in ("required_skills", "nice_to_have")
        for skill in data.get(field, [])
    ]
    return job, raw_skills, data


def extract_job_info(job_description: str, gemini_api_key: str, system_prompt: str, used_model: str) -> Tuple[Job, List[str], dict]:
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
    return parse_response(interaction.output_text)
