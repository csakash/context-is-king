"""State models for the LangGraph agent."""

from typing import TypedDict, List, Optional, Annotated, Literal, Dict, Any
from dataclasses import dataclass, field
import operator

from .enums import CodebaseType, ArchitecturePattern


# ============================================
# DATA MODELS
# ============================================

@dataclass
class FileChunk:
    """A chunk of a large file."""
    file_path: str
    start_line: int
    end_line: int
    content: str
    chunk_index: int
    total_chunks: int


@dataclass
class FileAnalysis:
    """Complete analysis of a single file."""
    # Identification
    path: str
    relative_path: str
    filename: str
    extension: str
    
    # Metrics
    line_count: int
    chunk_count: int
    
    # Classification
    file_type: str          # "source", "config", "test", "doc", "asset", "build"
    language: str           # "python", "typescript", "go", etc.
    layer: str              # "presentation", "business", "data", "infrastructure"
    
    # Analysis
    purpose: str            # LLM-generated description
    imports: List[str] = field(default_factory=list)
    exports: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)  # External packages used
    
    # Components
    classes: List[Dict[str, Any]] = field(default_factory=list)      # [{name, methods, description}]
    functions: List[Dict[str, Any]] = field(default_factory=list)    # [{name, params, description}]
    routes: List[Dict[str, Any]] = field(default_factory=list)       # [{path, method, handler}] for APIs
    components: List[Dict[str, Any]] = field(default_factory=list)   # [{name, props}] for frontend
    
    # Flags
    is_entry_point: bool = False
    is_config: bool = False
    is_test: bool = False
    
    # Raw chunks for reference
    chunks: List[FileChunk] = field(default_factory=list)


@dataclass
class DirectoryNode:
    """Node in the directory tree."""
    path: str
    name: str
    node_type: Literal["file", "directory"]
    children: List["DirectoryNode"] = field(default_factory=list)
    
    # Metadata
    file_count: int = 0
    total_lines: int = 0
    primary_language: str = ""


@dataclass
class ModuleInfo:
    """Information about a logical module/package."""
    name: str
    path: str
    purpose: str
    responsibility: str
    dependencies: List[str] = field(default_factory=list)
    dependents: List[str] = field(default_factory=list)
    files: List[str] = field(default_factory=list)
    public_interface: List[str] = field(default_factory=list)


@dataclass
class APIEndpoint:
    """API endpoint information."""
    path: str
    method: str
    handler_file: str
    handler_function: str
    description: str
    request_schema: Optional[str] = None
    response_schema: Optional[str] = None


@dataclass
class DatabaseModel:
    """Database model/schema information."""
    name: str
    file_path: str
    fields: List[Dict[str, str]] = field(default_factory=list)
    relationships: List[str] = field(default_factory=list)


# ============================================
# MAIN AGENT STATE
# ============================================

class AgentState(TypedDict):
    """Complete state for the codebase understanding agent."""
    
    # ─────────────────────────────────────────
    # INPUT
    # ─────────────────────────────────────────
    codebase_path: str
    
    # ─────────────────────────────────────────
    # EXPLORATION STATE
    # ─────────────────────────────────────────
    directory_tree: Optional[DirectoryNode]
    exploration_queue: List[str]
    explored_files: List[str]
    total_files: int
    files_processed: int
    
    # ─────────────────────────────────────────
    # CODEBASE CLASSIFICATION
    # ─────────────────────────────────────────
    codebase_type: CodebaseType
    detected_frameworks: List[str]
    detected_languages: List[str]
    architecture_pattern: ArchitecturePattern
    
    # ─────────────────────────────────────────
    # ORIENTATION DOCUMENTS
    # ─────────────────────────────────────────
    readme_content: Optional[str]
    config_files: List[Dict[str, Any]]
    documentation_files: List[str]
    
    # ─────────────────────────────────────────
    # FILE ANALYSES
    # ─────────────────────────────────────────
    file_analyses: Annotated[List[FileAnalysis], operator.add]
    
    # ─────────────────────────────────────────
    # ARCHITECTURE ARTIFACTS
    # ─────────────────────────────────────────
    modules: List[ModuleInfo]
    dependency_graph: Dict[str, List[str]]
    entry_points: List[str]
    api_endpoints: List[APIEndpoint]
    database_models: List[DatabaseModel]
    
    # ─────────────────────────────────────────
    # SYNTHESIS
    # ─────────────────────────────────────────
    executive_summary: Optional[str]
    architecture_description: Optional[str]
    component_descriptions: Dict[str, str]
    data_flow_description: Optional[str]
    
    # ─────────────────────────────────────────
    # DIAGRAMS (Mermaid format)
    # ─────────────────────────────────────────
    system_diagram: Optional[str]
    component_diagram: Optional[str]
    sequence_diagram: Optional[str]
    er_diagram: Optional[str]
    dependency_diagram: Optional[str]
    
    # ─────────────────────────────────────────
    # OUTPUT FILES CONTENT
    # ─────────────────────────────────────────
    system_architecture_md: Optional[str]
    agent_analysis_md: Optional[str]
    
    # ─────────────────────────────────────────
    # AGENT CONTROL
    # ─────────────────────────────────────────
    current_phase: str
    errors: Annotated[List[str], operator.add]
    warnings: Annotated[List[str], operator.add]
    reasoning_log: Annotated[List[str], operator.add]


def create_initial_state(codebase_path: str) -> AgentState:
    """Create an initial state for the agent."""
    return AgentState(
        codebase_path=codebase_path,
        directory_tree=None,
        exploration_queue=[],
        explored_files=[],
        total_files=0,
        files_processed=0,
        codebase_type=CodebaseType.UNKNOWN,
        detected_frameworks=[],
        detected_languages=[],
        architecture_pattern=ArchitecturePattern.UNKNOWN,
        readme_content=None,
        config_files=[],
        documentation_files=[],
        file_analyses=[],
        modules=[],
        dependency_graph={},
        entry_points=[],
        api_endpoints=[],
        database_models=[],
        executive_summary=None,
        architecture_description=None,
        component_descriptions={},
        data_flow_description=None,
        system_diagram=None,
        component_diagram=None,
        sequence_diagram=None,
        er_diagram=None,
        dependency_diagram=None,
        system_architecture_md=None,
        agent_analysis_md=None,
        current_phase="initialized",
        errors=[],
        warnings=[],
        reasoning_log=[],
    )
