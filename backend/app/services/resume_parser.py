
import json

from groq import Groq

from app.core.config import GROQ_API_KEY, GROQ_MODEL
from app.schemas.resume import Resume


client = Groq(api_key=GROQ_API_KEY)


def parse_resume(resume_text: str) -> Resume:
    """
    Extract structured professional information from resume text
    using Groq and validate it with the Resume Pydantic model.
    """

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    
    prompt = f"""
You are an expert resume information extraction system.

Extract professional information from the resume.

Follow this exact JSON schema:
{json.dumps(Resume.model_json_schema(), indent=2)}

Rules:
1. Extract only information explicitly available in the resume.
2. Never invent or assume missing information.
3. Education must be a list of objects containing:
   degree, institution, start_year, end_year.
4. Experience must be a list of objects matching the schema.
5. Use empty strings for missing text fields.
6. Use null for missing education years.
7. Use empty arrays for missing list fields.
8. Return valid JSON only. No explanations.

RESUME:
{resume_text}
"""


    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You extract structured resume information accurately."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    response_content = response.choices[0].message.content

    if not response_content:
        raise ValueError("Groq returned an empty response.")

    try:
        resume_data = json.loads(response_content)
        resume = Resume.model_validate(resume_data)
        return resume

    except (json.JSONDecodeError, ValueError) as error:
        raise ValueError(
            f"Failed to parse or validate resume data: {error}"
        ) from error
