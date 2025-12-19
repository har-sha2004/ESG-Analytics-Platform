from pydantic import BaseModel, Field
from typing import Optional, Literal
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


class ESGDocumentBase(BaseModel):
    company_id: str
    document_type: Literal["pdf_report", "news_article", "financial_data"] = "pdf_report"
    title: str
    source: Optional[str] = None
    url: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None


class ESGDocumentCreate(ESGDocumentBase):
    pass


class ESGDocumentInDB(ESGDocumentBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    extracted_text: Optional[str] = None
    processing_status: Literal["pending", "processing", "completed", "failed"] = "pending"
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    uploaded_by: Optional[str] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ESGDocument(ESGDocumentBase):
    id: str
    extracted_text: Optional[str] = None
    processing_status: str
    error_message: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    uploaded_by: Optional[str] = None

    class Config:
        from_attributes = True
