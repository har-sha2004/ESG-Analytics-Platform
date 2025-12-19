from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from typing import List, Optional
from models.user import User
from models.esg_analysis import ESGAnalysis, ESGAnalysisCreate, ESGAnalysisInDB
from models.esg_score import ESGScore, ESGScoreCreate, ESGTrend
from utils.auth import get_current_active_user
from database.mongodb import get_database
from services.nlp_pipeline import get_nlp_pipeline
from services.greenwashing_detector import GreenwashingDetector
from services.esg_scorer import ESGScorer
from datetime import datetime, timedelta
from bson import ObjectId
import time
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.post("/analyze/{company_id}", status_code=status.HTTP_202_ACCEPTED)
async def analyze_company(
    company_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user)
):
    """Trigger ESG analysis for a company"""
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
    
    # Get documents for this company
    documents = await db.esg_documents.find({
        "company_id": company_id,
        "processing_status": "completed"
    }).to_list(length=100)
    
    if not documents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No processed documents found for this company"
        )
    
    # Process in background (for now, do it synchronously for simplicity)
    await process_company_analysis(company_id, documents, db)
    
    return {"message": "Analysis started", "company_id": company_id}


async def process_company_analysis(company_id: str, documents: List[dict], db):
    """Process ESG analysis for a company"""
    try:
        nlp = get_nlp_pipeline()
        detector = GreenwashingDetector()
        
        analyses = []
        
        for doc in documents:
            start_time = time.time()
            
            text = doc.get("extracted_text", "")
            if not text:
                continue
            
            # Run NLP pipeline
            entities = nlp.extract_entities(text)
            topics = nlp.classify_topics(text)
            sentiment = nlp.analyze_sentiment(text)
            greenwashing = detector.detect(text)
            key_phrases = nlp.extract_key_phrases(text)
            esg_keywords = nlp.extract_esg_keywords(text)
            
            processing_time = time.time() - start_time
            
            # Create analysis record
            analysis_dict = {
                "company_id": company_id,
                "document_id": str(doc["_id"]),
                "entities": [e.model_dump() for e in entities],
                "topics": topics.model_dump(),
                "sentiment": sentiment.model_dump(),
                "greenwashing": greenwashing.model_dump(),
                "key_phrases": key_phrases,
                "esg_keywords": esg_keywords,
                "created_at": datetime.utcnow(),
                "processing_time": processing_time
            }
            
            result = await db.esg_analyses.insert_one(analysis_dict)
            analysis_dict["id"] = str(result.inserted_id)
            
            # Convert to ESGAnalysis object
            analyses.append(ESGAnalysis(**analysis_dict))
        
        if analyses:
            # Calculate ESG scores
            scores, explanation, confidence = ESGScorer.calculate_scores(analyses)
            
            # Save scores
            score_dict = {
                "company_id": company_id,
                "scores": scores.model_dump(),
                "explanation": explanation.model_dump(),
                "confidence_score": confidence,
                "data_sources": [str(doc["_id"]) for doc in documents],
                "created_at": datetime.utcnow(),
                "analysis_id": str(analyses[0].id) if analyses else None
            }
            
            await db.esg_scores.insert_one(score_dict)
            
            logger.info(f"Analysis completed for company {company_id}")
        
    except Exception as e:
        logger.error(f"Error processing company analysis: {e}")


@router.get("/scores/{company_id}", response_model=ESGScore)
async def get_company_scores(
    company_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get current ESG scores for a company"""
    db = get_database()
    
    # Get most recent score
    score = await db.esg_scores.find_one(
        {"company_id": company_id},
        sort=[("created_at", -1)]
    )
    
    if not score:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No ESG scores found for this company"
        )
    
    score["id"] = str(score["_id"])
    return ESGScore(**score)


@router.get("/scores/{company_id}/history", response_model=List[ESGScore])
async def get_score_history(
    company_id: str,
    limit: int = 10,
    current_user: User = Depends(get_current_active_user)
):
    """Get historical ESG scores for a company"""
    db = get_database()
    
    cursor = db.esg_scores.find(
        {"company_id": company_id}
    ).sort("created_at", -1).limit(limit)
    
    scores = await cursor.to_list(length=limit)
    
    for score in scores:
        score["id"] = str(score["_id"])
    
    return [ESGScore(**score) for score in scores]


@router.get("/trends/{company_id}", response_model=ESGTrend)
async def get_trends(
    company_id: str,
    days: int = 90,
    current_user: User = Depends(get_current_active_user)
):
    """Get trend analysis for a company"""
    db = get_database()
    
    # Get scores from the last N days
    since_date = datetime.utcnow() - timedelta(days=days)
    
    cursor = db.esg_scores.find({
        "company_id": company_id,
        "created_at": {"$gte": since_date}
    }).sort("created_at", 1)
    
    scores = await cursor.to_list(length=100)
    
    if len(scores) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient data for trend analysis"
        )
    
    # Calculate trends
    first_score = scores[0]["scores"]
    last_score = scores[-1]["scores"]
    
    change_percentage = {
        "environmental": ((last_score["environmental"] - first_score["environmental"]) / first_score["environmental"] * 100) if first_score["environmental"] > 0 else 0,
        "social": ((last_score["social"] - first_score["social"]) / first_score["social"] * 100) if first_score["social"] > 0 else 0,
        "governance": ((last_score["governance"] - first_score["governance"]) / first_score["governance"] * 100) if first_score["governance"] > 0 else 0,
        "overall": ((last_score["overall"] - first_score["overall"]) / first_score["overall"] * 100) if first_score["overall"] > 0 else 0,
    }
    
    # Determine trend direction
    avg_change = sum(change_percentage.values()) / len(change_percentage)
    if avg_change > 5:
        trend_direction = "improving"
    elif avg_change < -5:
        trend_direction = "declining"
    else:
        trend_direction = "stable"
    
    # Format scores history
    scores_history = []
    for score in scores:
        scores_history.append({
            "date": score["created_at"].isoformat(),
            "scores": score["scores"]
        })
    
    return ESGTrend(
        company_id=company_id,
        scores_history=scores_history,
        trend_direction=trend_direction,
        change_percentage=change_percentage,
        period_days=days
    )


@router.get("/compare")
async def compare_companies(
    company_ids: str,  # Comma-separated IDs
    current_user: User = Depends(get_current_active_user)
):
    """Compare ESG scores across multiple companies"""
    db = get_database()
    
    ids = company_ids.split(",")
    
    if len(ids) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 10 companies can be compared at once"
        )
    
    comparison_data = []
    
    for company_id in ids:
        company_id = company_id.strip()
        
        # Get company info
        try:
            company = await db.companies.find_one({"_id": ObjectId(company_id)})
            if not company:
                continue
        except:
            continue
        
        # Get latest score
        score = await db.esg_scores.find_one(
            {"company_id": company_id},
            sort=[("created_at", -1)]
        )
        
        if score:
            comparison_data.append({
                "company_id": company_id,
                "company_name": company["name"],
                "scores": score["scores"],
                "created_at": score["created_at"].isoformat()
            })
    
    return {"companies": comparison_data}


@router.get("/insights/{company_id}")
async def get_insights(
    company_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get AI-generated insights for a company"""
    db = get_database()
    
    # Get latest score with explanation
    score = await db.esg_scores.find_one(
        {"company_id": company_id},
        sort=[("created_at", -1)]
    )
    
    if not score:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No analysis found for this company"
        )
    
    # Get company info
    try:
        company = await db.companies.find_one({"_id": ObjectId(company_id)})
    except:
        company = None
    
    insights = {
        "company_name": company["name"] if company else "Unknown",
        "overall_score": score["scores"]["overall"],
        "rating": ESGScorer.categorize_score(score["scores"]["overall"]),
        "scores_breakdown": score["scores"],
        "key_insights": score["explanation"]["key_factors"],
        "strengths": score["explanation"]["positive_indicators"],
        "concerns": score["explanation"]["negative_indicators"],
        "risks": score["explanation"]["risk_alerts"],
        "confidence": score.get("confidence_score", 0.0),
        "last_updated": score["created_at"].isoformat()
    }
    
    return insights
