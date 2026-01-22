"""Pydantic models for API requests and responses."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class AnalyzeRequest(BaseModel):
    """Request model for codebase analysis."""
    codebase_path: str = Field(
        ...,
        description="Absolute path to the codebase directory to analyze",
        examples=["/Users/akash/projects/my-saas-app"]
    )


class AnalyzeResponse(BaseModel):
    """Response model for codebase analysis."""
    status: str = Field(
        ...,
        description="Status of the analysis (success, error, in_progress)"
    )
    architecture_file: Optional[str] = Field(
        None,
        description="Path to the generated system_architecture.md file"
    )
    analysis_file: Optional[str] = Field(
        None,
        description="Path to the generated agent_analysis.md file"
    )
    summary: Optional[str] = Field(
        None,
        description="Executive summary of the codebase"
    )
    codebase_type: Optional[str] = Field(
        None,
        description="Detected type of codebase (frontend, backend, fullstack, etc.)"
    )
    frameworks: Optional[List[str]] = Field(
        None,
        description="Detected frameworks used in the codebase"
    )
    languages: Optional[List[str]] = Field(
        None,
        description="Detected programming languages"
    )
    files_analyzed: Optional[int] = Field(
        None,
        description="Number of files analyzed"
    )
    errors: Optional[List[str]] = Field(
        None,
        description="List of errors encountered during analysis"
    )
    warnings: Optional[List[str]] = Field(
        None,
        description="List of warnings generated during analysis"
    )
    duration_seconds: Optional[float] = Field(
        None,
        description="Time taken to complete the analysis"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp of the analysis"
    )


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = "healthy"
    version: str = "0.1.0"
    timestamp: datetime = Field(default_factory=datetime.now)
