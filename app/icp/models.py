"""
ICP Models and Types
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field
from enum import Enum


class EmployeeRange(str, Enum):
    """Employee count ranges"""
    RANGE_1_5 = "1-5"
    RANGE_5_20 = "5-20"
    RANGE_20_50 = "20-50"
    RANGE_50_200 = "50-200"
    RANGE_200_PLUS = "200+"


class DigitalMaturity(str, Enum):
    """Digital presence maturity levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class LeadTier(str, Enum):
    """Lead quality tiers based on ICP fit score"""
    A = "A"
    B = "B"
    C = "C"


class ICP(BaseModel):
    """Ideal Customer Profile configuration"""
    cities: List[str] = Field(
        default_factory=list,
        description="Target cities"
    )
    industries: List[str] = Field(
        default_factory=list,
        description="Target industries/categories (case-insensitive)"
    )
    employee_ranges: List[EmployeeRange] = Field(
        default_factory=lambda: [
            EmployeeRange.RANGE_5_20,
            EmployeeRange.RANGE_20_50,
            EmployeeRange.RANGE_50_200
        ],
        description="Target employee count ranges"
    )


class RawLead(BaseModel):
    """Raw lead data from scrapers"""
    company_name: Optional[str] = None
    website: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    instagram_url: Optional[str] = None
    category: Optional[str] = None


class NormalizedLead(BaseModel):
    """Normalized and cleaned lead data"""
    company_name: str
    website: str
    email: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    domain: Optional[str] = None
    linkedin_url: Optional[str] = None
    instagram_url: Optional[str] = None
    category: Optional[str] = None


class EnrichedLead(NormalizedLead):
    """Lead with enriched attributes"""
    has_website: bool
    has_social: bool
    employee_range: EmployeeRange
    digital_maturity: DigitalMaturity


class QualifiedLead(EnrichedLead):
    """Fully qualified lead with ICP scoring"""
    icp_fit_score: int = Field(ge=0, le=100)
    tier: LeadTier
