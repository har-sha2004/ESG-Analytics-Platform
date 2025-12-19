from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


class ESGScoreBreakdown(BaseModel):
    environmental: float = Field(ge=0, le=100)
    social: float = Field(ge=0, le=100)
    governance: float = Field(ge=0, le=100)
    overall: float = Field(ge=0, le=100)


class ESGScoreExplanation(BaseModel):
    key_factors: List[str] = []
    positive_indicators: List[str] = []
    negative_indicators: List[str] = []
    risk_alerts: List[str] = []


class ESGScoreBase(BaseModel):
    company_id: str
    scores: ESGScoreBreakdown
    explanation: Optional[ESGScoreExplanation] = None
    confidence_score: Optional[float] = Field(default=None, ge=0, le=1)
    data_sources: List[str] = []


class ESGScoreCreate(ESGScoreBase):
    pass


class ESGScoreInDB(ESGScoreBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    analysis_id: Optional[str] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ESGScore(ESGScoreBase):
    id: str
    created_at: datetime
    analysis_id: Optional[str] = None

    class Config:
        from_attributes = True


class ESGTrend(BaseModel):
    company_id: str
    scores_history: List[Dict[str, Any]]
    trend_direction: str  # "improving", "declining", "stable"
    change_percentage: Dict[str, float]
    period_days: int
