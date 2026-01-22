"""FastAPI routes for the codebase understanding agent."""

from pathlib import Path
from datetime import datetime
import time
from typing import Optional

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field

from ..models.schemas import AnalyzeRequest, AnalyzeResponse, HealthResponse
from ..services.analyzer import CodebaseAnalyzer


router = APIRouter()

# Store for background job status
_job_status = {}


class JobStatus(BaseModel):
    """Status of a background analysis job."""
    job_id: str
    status: str  # "pending", "running", "complete", "error"
    progress: Optional[float] = None
    message: Optional[str] = None
    result: Optional[AnalyzeResponse] = None


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="0.1.0",
        timestamp=datetime.now(),
    )


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_codebase(request: AnalyzeRequest):
    """
    Analyze a codebase and generate documentation.
    
    This endpoint runs synchronously and returns when analysis is complete.
    For large codebases, consider using /analyze/async instead.
    """
    # Validate path
    codebase_path = Path(request.codebase_path).resolve()
    
    if not codebase_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Path does not exist: {request.codebase_path}"
        )
    
    if not codebase_path.is_dir():
        raise HTTPException(
            status_code=400,
            detail=f"Path is not a directory: {request.codebase_path}"
        )
    
    try:
        start_time = time.time()
        
        # Run analysis
        analyzer = CodebaseAnalyzer()
        arch_path, analysis_path = analyzer.analyze(str(codebase_path))
        
        duration = time.time() - start_time
        
        # Get final state for response
        # Note: In a real implementation, we'd return the state from analyzer
        return AnalyzeResponse(
            status="success",
            architecture_file=arch_path,
            analysis_file=analysis_path,
            summary="Analysis complete. See generated files for details.",
            duration_seconds=duration,
            timestamp=datetime.now(),
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/analyze/async")
async def analyze_codebase_async(
    request: AnalyzeRequest,
    background_tasks: BackgroundTasks,
):
    """
    Start an asynchronous codebase analysis.
    
    Returns a job ID that can be used to check status via /analyze/status/{job_id}.
    """
    # Validate path
    codebase_path = Path(request.codebase_path).resolve()
    
    if not codebase_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Path does not exist: {request.codebase_path}"
        )
    
    if not codebase_path.is_dir():
        raise HTTPException(
            status_code=400,
            detail=f"Path is not a directory: {request.codebase_path}"
        )
    
    # Generate job ID
    job_id = f"job_{int(time.time() * 1000)}"
    
    # Initialize job status
    _job_status[job_id] = JobStatus(
        job_id=job_id,
        status="pending",
        message="Analysis queued",
    )
    
    # Add background task
    background_tasks.add_task(
        _run_analysis_background,
        job_id,
        str(codebase_path),
    )
    
    return {"job_id": job_id, "status": "pending"}


@router.get("/analyze/status/{job_id}")
async def get_analysis_status(job_id: str):
    """Get the status of an async analysis job."""
    if job_id not in _job_status:
        raise HTTPException(
            status_code=404,
            detail=f"Job not found: {job_id}"
        )
    
    return _job_status[job_id]


async def _run_analysis_background(job_id: str, codebase_path: str):
    """Background task to run analysis."""
    try:
        _job_status[job_id].status = "running"
        _job_status[job_id].message = "Analysis in progress..."
        
        start_time = time.time()
        
        analyzer = CodebaseAnalyzer()
        arch_path, analysis_path = await analyzer.analyze_async(codebase_path)
        
        duration = time.time() - start_time
        
        _job_status[job_id].status = "complete"
        _job_status[job_id].message = "Analysis complete"
        _job_status[job_id].result = AnalyzeResponse(
            status="success",
            architecture_file=arch_path,
            analysis_file=analysis_path,
            summary="Analysis complete. See generated files for details.",
            duration_seconds=duration,
            timestamp=datetime.now(),
        )
        
    except Exception as e:
        _job_status[job_id].status = "error"
        _job_status[job_id].message = f"Analysis failed: {str(e)}"


@router.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Context King",
        "description": "Universal Codebase Understanding Agent",
        "version": "0.1.0",
        "endpoints": {
            "health": "/health",
            "analyze": "/analyze (POST)",
            "analyze_async": "/analyze/async (POST)",
            "status": "/analyze/status/{job_id} (GET)",
        }
    }
