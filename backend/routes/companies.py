from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from models.company import Company, CompanyCreate, CompanyUpdate, CompanyInDB
from models.user import User
from utils.auth import get_current_active_user, require_role
from database.mongodb import get_database
from datetime import datetime
from bson import ObjectId

router = APIRouter(prefix="/api/companies", tags=["Companies"])


@router.get("", response_model=List[Company])
async def get_companies(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """Get list of all companies"""
    db = get_database()
    
    cursor = db.companies.find().skip(skip).limit(limit).sort("name", 1)
    companies = await cursor.to_list(length=limit)
    
    # Convert ObjectId to string
    for company in companies:
        company["id"] = str(company["_id"])
    
    return [Company(**company) for company in companies]


@router.post("", response_model=Company, status_code=status.HTTP_201_CREATED)
async def create_company(
    company: CompanyCreate,
    current_user: User = Depends(require_role("admin"))
):
    """Create a new company (Admin only)"""
    db = get_database()
    
    # Check if company with same ticker exists
    if company.ticker:
        existing = await db.companies.find_one({"ticker": company.ticker})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Company with this ticker already exists"
            )
    
    # Create company document
    company_dict = company.model_dump()
    company_dict["created_at"] = datetime.utcnow()
    company_dict["updated_at"] = datetime.utcnow()
    company_dict["created_by"] = current_user.email
    
    # Insert into database
    result = await db.companies.insert_one(company_dict)
    
    # Fetch created company
    created_company = await db.companies.find_one({"_id": result.inserted_id})
    created_company["id"] = str(created_company["_id"])
    
    return Company(**created_company)


@router.get("/{company_id}", response_model=Company)
async def get_company(
    company_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific company by ID"""
    db = get_database()
    
    try:
        company = await db.companies.find_one({"_id": ObjectId(company_id)})
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid company ID"
        )
    
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found"
        )
    
    company["id"] = str(company["_id"])
    return Company(**company)


@router.put("/{company_id}", response_model=Company)
async def update_company(
    company_id: str,
    company_update: CompanyUpdate,
    current_user: User = Depends(require_role("admin"))
):
    """Update a company (Admin only)"""
    db = get_database()
    
    try:
        obj_id = ObjectId(company_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid company ID"
        )
    
    # Check if company exists
    existing_company = await db.companies.find_one({"_id": obj_id})
    if not existing_company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found"
        )
    
    # Update only provided fields
    update_data = {k: v for k, v in company_update.model_dump().items() if v is not None}
    
    if update_data:
        update_data["updated_at"] = datetime.utcnow()
        await db.companies.update_one(
            {"_id": obj_id},
            {"$set": update_data}
        )
    
    # Fetch updated company
    updated_company = await db.companies.find_one({"_id": obj_id})
    updated_company["id"] = str(updated_company["_id"])
    
    return Company(**updated_company)


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: str,
    current_user: User = Depends(require_role("admin"))
):
    """Delete a company (Admin only)"""
    db = get_database()
    
    try:
        obj_id = ObjectId(company_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid company ID"
        )
    
    result = await db.companies.delete_one({"_id": obj_id})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found"
        )
    
    return None
