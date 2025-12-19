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


class Entity(BaseModel):
    text: str
    label: str
    start: int
    end: int


class TopicClassification(BaseModel):
    environmental: float = 0.0
    social: float = 0.0
    governance: float = 0.0
    primary_topic: str = "general"


class SentimentAnalysis(BaseModel):
    label: str  # "positive", "negative", "neutral"
    score: float
    confidence: float


class GreenwashingIndicators(BaseModel):
    detected: bool = False
    confidence: float = 0.0
    indicators: List[str] = []
    suspicious_claims: List[str] = []


class ESGAnalysisBase(BaseModel):
    company_id: str
    document_id: str
    entities: List[Entity] = []
    topics: TopicClassification
    sentiment: SentimentAnalysis
    greenwashing: GreenwashingIndicators
    key_phrases: List[str] = []
    esg_keywords: Dict[str, List[str]] = {}


class ESGAnalysisCreate(ESGAnalysisBase):
    pass


class ESGAnalysisInDB(ESGAnalysisBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processing_time: Optional[float] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ESGAnalysis(ESGAnalysisBase):
    id: str
    created_at: datetime
    processing_time: Optional[float] = None

    class Config:
        from_attributes = True
