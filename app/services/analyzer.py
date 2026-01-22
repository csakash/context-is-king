"""Main analyzer orchestrator service."""

from pathlib import Path
from typing import Tuple
import time

from ..models.state import AgentState, create_initial_state
from ..graph.workflow import create_workflow


class CodebaseAnalyzer:
    """
    Main service for analyzing codebases.
    
    Orchestrates the LangGraph workflow and handles output generation.
    """
    
    def __init__(self):
        """Initialize the analyzer with a compiled workflow."""
        self.workflow = create_workflow()
    
    def analyze(self, codebase_path: str, output_dir: str = None) -> Tuple[str, str]:
        """
        Analyze a codebase and generate documentation.
        
        Args:
            codebase_path: Path to the codebase directory
            output_dir: Optional directory for output files (defaults to codebase_path)
            
        Returns:
            Tuple of (system_architecture_md path, agent_analysis_md path)
        """
        # Validate path
        root = Path(codebase_path).resolve()
        if not root.exists():
            raise ValueError(f"Path does not exist: {codebase_path}")
        if not root.is_dir():
            raise ValueError(f"Path is not a directory: {codebase_path}")
        
        # Set output directory
        if output_dir is None:
            output_dir = str(root)
        else:
            output_dir = str(Path(output_dir).resolve())
            Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Create initial state
        initial_state = create_initial_state(str(root))
        
        # Run the workflow
        start_time = time.time()
        final_state = self.workflow.invoke(initial_state)
        duration = time.time() - start_time
        
        # Write output files
        arch_path = Path(output_dir) / "system_architecture.md"
        analysis_path = Path(output_dir) / "agent_analysis.md"
        
        arch_content = final_state.get("system_architecture_md", "")
        analysis_content = final_state.get("agent_analysis_md", "")
        
        if arch_content:
            arch_path.write_text(arch_content, encoding='utf-8')
        
        if analysis_content:
            analysis_path.write_text(analysis_content, encoding='utf-8')
        
        print(f"\n✅ Analysis complete in {duration:.1f}s")
        print(f"   📄 {arch_path}")
        print(f"   📄 {analysis_path}")
        
        return str(arch_path), str(analysis_path)
    
    async def analyze_async(self, codebase_path: str, output_dir: str = None) -> Tuple[str, str]:
        """
        Async version of analyze.
        
        Args:
            codebase_path: Path to the codebase directory
            output_dir: Optional directory for output files
            
        Returns:
            Tuple of (system_architecture_md path, agent_analysis_md path)
        """
        # Validate path
        root = Path(codebase_path).resolve()
        if not root.exists():
            raise ValueError(f"Path does not exist: {codebase_path}")
        if not root.is_dir():
            raise ValueError(f"Path is not a directory: {codebase_path}")
        
        # Set output directory
        if output_dir is None:
            output_dir = str(root)
        else:
            output_dir = str(Path(output_dir).resolve())
            Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Create initial state
        initial_state = create_initial_state(str(root))
        
        # Run the workflow
        start_time = time.time()
        final_state = await self.workflow.ainvoke(initial_state)
        duration = time.time() - start_time
        
        # Write output files
        arch_path = Path(output_dir) / "system_architecture.md"
        analysis_path = Path(output_dir) / "agent_analysis.md"
        
        arch_content = final_state.get("system_architecture_md", "")
        analysis_content = final_state.get("agent_analysis_md", "")
        
        if arch_content:
            arch_path.write_text(arch_content, encoding='utf-8')
        
        if analysis_content:
            analysis_path.write_text(analysis_content, encoding='utf-8')
        
        return str(arch_path), str(analysis_path)
    
    def get_state_summary(self, state: AgentState) -> dict:
        """
        Get a summary of the analysis state.
        
        Args:
            state: AgentState to summarize
            
        Returns:
            Summary dict
        """
        return {
            "codebase_type": str(state.get("codebase_type", "unknown")),
            "architecture_pattern": str(state.get("architecture_pattern", "unknown")),
            "frameworks": state.get("detected_frameworks", []),
            "languages": state.get("detected_languages", []),
            "total_files": state.get("total_files", 0),
            "files_processed": state.get("files_processed", 0),
            "modules_found": len(state.get("modules", [])),
            "api_endpoints": len(state.get("api_endpoints", [])),
            "database_models": len(state.get("database_models", [])),
            "errors": len(state.get("errors", [])),
            "warnings": len(state.get("warnings", [])),
        }
