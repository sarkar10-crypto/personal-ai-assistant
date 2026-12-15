
# from pydantic import BaseModel, Field


# class Experience(BaseModel):
#     company: str = ""
#     role: str = ""
#     duration: str = ""
#     description: str = ""
#     skills_used: list[str] = Field(default_factory=list)


# class Resume(BaseModel):
#     name: str = ""
#     email: str = ""
#     phone: str = ""

#     total_experience_years: float = 0.0

#     skills: list[str] = Field(default_factory=list)
#     experiences: list[Experience] = Field(default_factory=list)
#     education: list[str] = Field(default_factory=list)
#     projects: list[str] = Field(default_factory=list)
#     certifications: list[str] = Field(default_factory=list)





from pydantic import BaseModel, Field


class Experience(BaseModel):
    company: str = ""
    role: str = ""
    duration: str = ""
    description: str = ""
    skills_used: list[str] = Field(default_factory=list)


class Education(BaseModel):
    degree: str = ""
    institution: str = ""
    start_year: int | None = None
    end_year: int | None = None


class Resume(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""

    total_experience_years: float = 0.0

    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)

