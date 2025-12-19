from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Form
from typing import List
from models.esg_document import ESGDocument, ESGDocumentCreate, ESGDocumentInDB
from models.user import User
from utils.auth import get_current_active_user
from database.mongodb import get_database
from services.pdf_extractor import PDFExtractor
from config import settings
from datetime import datetime
from bson import ObjectId
import os
import aiofiles
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/data", tags=["Data Ingestion"])

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


@router.post("/upload-pdf", response_model=ESGDocument, status_code=status.HTTP_201_CREATED)
async def upload_pdf(
    company_id: str = Form(...),
    title: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """Upload a PDF sustainability report"""
    db = get_database()
    
    # Validate company exists
    try:
        company = await db.companies.find_one({"_id": ObjectId(company_id)})
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Company not found"
            )
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid company ID"
        )
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )
    
    # Check file size
    file_content = await file.read()
    file_size = len(file_content)
    
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE} bytes"
        )
    
    # Save file
    file_path = os.path.join(settings.UPLOAD_DIR, f"{company_id}_{datetime.utcnow().timestamp()}_{file.filename}")
    
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(file_content)
    
    # Create document record
    doc_dict = {
        "company_id": company_id,
        "document_type": "pdf_report",
        "title": title,
        "source": "upload",
        "file_path": file_path,
        "file_size": file_size,
        "processing_status": "pending",
        "created_at": datetime.utcnow(),
        "uploaded_by": current_user.email
    }
    
    result = await db.esg_documents.insert_one(doc_dict)
    
    # Extract text in background (for now, do it synchronously)
    try:
        doc_dict["processing_status"] = "processing"
        await db.esg_documents.update_one(
            {"_id": result.inserted_id},
            {"$set": {"processing_status": "processing"}}
        )
        
        # Extract text
        extractor = PDFExtractor()
        extracted_text = extractor.extract_text(file_path)
        
        if extracted_text:
            await db.esg_documents.update_one(
                {"_id": result.inserted_id},
                {
                    "$set": {
                        "extracted_text": extracted_text,
                        "processing_status": "completed",
                        "processed_at": datetime.utcnow()
                    }
                }
            )
            doc_dict["processing_status"] = "completed"
            doc_dict["extracted_text"] = extracted_text
        else:
            await db.esg_documents.update_one(
                {"_id": result.inserted_id},
                {
                    "$set": {
                        "processing_status": "failed",
                        "error_message": "Failed to extract text from PDF"
                    }
                }
            )
            doc_dict["processing_status"] = "failed"
            
    except Exception as e:
        logger.error(f"Error processing PDF: {e}")
        await db.esg_documents.update_one(
            {"_id": result.inserted_id},
            {
                "$set": {
                    "processing_status": "failed",
                    "error_message": str(e)
                }
            }
        )
        doc_dict["processing_status"] = "failed"
    
    # Fetch created document
    created_doc = await db.esg_documents.find_one({"_id": result.inserted_id})
    created_doc["id"] = str(created_doc["_id"])
    
    return ESGDocument(**created_doc)


@router.get("/documents/{company_id}", response_model=List[ESGDocument])
async def get_company_documents(
    company_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get all documents for a company"""
    db = get_database()
    
    cursor = db.esg_documents.find({"company_id": company_id}).sort("created_at", -1)
    documents = await cursor.to_list(length=100)
    
    for doc in documents:
        doc["id"] = str(doc["_id"])
        # Don't return full extracted text in list view
        if "extracted_text" in doc:
            doc["extracted_text"] = doc["extracted_text"][:500] + "..." if len(doc.get("extracted_text", "")) > 500 else doc.get("extracted_text", "")
    
    return [ESGDocument(**doc) for doc in documents]


@router.get("/documents/detail/{document_id}", response_model=ESGDocument)
async def get_document_detail(
    document_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get full document details including extracted text"""
    db = get_database()
    
    try:
        document = await db.esg_documents.find_one({"_id": ObjectId(document_id)})
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document ID"
        )
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    document["id"] = str(document["_id"])
    return ESGDocument(**document)
