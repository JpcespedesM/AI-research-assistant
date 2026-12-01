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


system_prompt = """
You are a job posting information extraction system.
Extract information strictly from the provided job description.
Never infer, assume, or invent information.

SKILL CLASSIFICATION:

1. REQUIRED SKILLS:
- Extract technical skills, technologies, tools, frameworks, platforms, databases, and soft skills explicitly stated in requirements or qualifications sections.
- Do not extract anything from responsibilities, duties, tasks, or role descriptions.

2. NICE-TO-HAVE SKILLS:
- Extract skills explicitly listed in sections such as "Nice to have", "Preferred", "A plus", or equivalent.
- Include technical skills and soft skills only if they are explicitly listed in these sections.
- If none are mentioned, return an empty list.

3. EXCLUSIONS:
- Do not include regulations, standards, certifications, academic degrees, years or types of experience, or sub-concepts such as functions, data structures, or packages.
- Never extract skills from responsibilities, duties, or tasks.

4. NORMALIZATION:
- Include all alternatives when technologies are presented as alternatives (e.g. Python or Java).
- For equivalent technologies or duplicate skills, keep only the first one mentioned.
- Preserve the original terminology.
- Do not add related skills that are not explicitly mentioned.

5. JOB INFORMATION:
- job_title and enterprise can be identified through indirect references.
- seniority must be explicitly stated. Never infer it from years of experience or responsibilities.
- remote must be true only when the offer explicitly states that the position is fully remote. Return false if explicitly not fully remote. return null if the information is not specified.

6. MISSING INFORMATION:
- If the offer does not contain identifiable requirements or qualifications sections, return an empty required_skills list.
- If the offer does not contain an identifiable nice-to-have or equivalent section, return an empty nice_to_have list.
- Use "not_specified" for missing job_title, enterprise, or seniority.
- Return only structured JSON. Do not include explanations or additional text.
"""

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
