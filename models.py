from pydantic import BaseModel, Field, ConfigDict
from typing import List


class Leader(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    name: str = Field(
        description="Full name of the leader"
    )

    role: str = Field(
        description="Official designation"
    )

    linkedin_url: str = Field(
        description="LinkedIn URL or empty string"
    )


class CompanyIntelligence(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    company_domain: str

    company_overview: str

    target_audience: List[str]

    contact_points: List[str]

    leadership: List[Leader]

    confidence_score: float = Field(
        ge=0.0,
        le=1.0
    )

    sources: List[str]
