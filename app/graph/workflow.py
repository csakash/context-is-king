"""LangGraph workflow definition."""

from langgraph.graph import StateGraph, END

from ..models.state import AgentState
from .nodes.build_tree import build_directory_tree_node
from .nodes.extract_orientation import extract_orientation_node
from .nodes.identify_type import identify_codebase_type_node
from .nodes.process_file import process_next_file_node
from .nodes.build_graph import build_dependency_graph_node
from .nodes.extract_api import extract_api_schema_node
from .nodes.extract_models import extract_data_models_node
from .nodes.synthesize import synthesize_architecture_node
from .nodes.generate_diagrams import generate_diagrams_node
from .nodes.generate_output import generate_output_files_node


def should_continue_exploration(state: AgentState) -> str:
    """
    Conditional edge: determine if we should continue processing files or move on.
    
    Args:
        state: Current agent state
        
    Returns:
        "process_file" to continue, "build_graph" to move to next phase
    """
    queue = state.get("exploration_queue", [])
    explored = state.get("explored_files", [])
    
    # If there are more files to process
    if queue and len(queue) > len(explored):
        return "process_file"
    
    return "build_graph"


def create_workflow() -> StateGraph:
    """
    Create and compile the LangGraph workflow for codebase analysis.
    
    The workflow follows this structure:
    
    START
      │
      ▼
    build_tree ──► extract_orientation ──► identify_type
                                                │
                                                ▼
                                          process_file ◄─┐
                                                │        │
                                          (conditional)──┘
                                                │
                                                ▼
                                          build_graph
                                                │
                                                ▼
                                          extract_api
                                                │
                                                ▼
                                         extract_models
                                                │
                                                ▼
                                          synthesize
                                                │
                                                ▼
                                       generate_diagrams
                                                │
                                                ▼
                                       generate_output
                                                │
                                                ▼
                                               END
    
    Returns:
        Compiled StateGraph workflow
    """
    # Create the graph
    workflow = StateGraph(AgentState)
    
    # Add all nodes
    workflow.add_node("build_tree", build_directory_tree_node)
    workflow.add_node("extract_orientation", extract_orientation_node)
    workflow.add_node("identify_type", identify_codebase_type_node)
    workflow.add_node("process_file", process_next_file_node)
    workflow.add_node("build_graph", build_dependency_graph_node)
    workflow.add_node("extract_api", extract_api_schema_node)
    workflow.add_node("extract_models", extract_data_models_node)
    workflow.add_node("synthesize", synthesize_architecture_node)
    workflow.add_node("generate_diagrams", generate_diagrams_node)
    workflow.add_node("generate_output", generate_output_files_node)
    
    # Set entry point
    workflow.set_entry_point("build_tree")
    
    # Add linear edges
    workflow.add_edge("build_tree", "extract_orientation")
    workflow.add_edge("extract_orientation", "identify_type")
    workflow.add_edge("identify_type", "process_file")
    
    # Add conditional edge for file processing loop
    workflow.add_conditional_edges(
        "process_file",
        should_continue_exploration,
        {
            "process_file": "process_file",
            "build_graph": "build_graph",
        }
    )
    
    # Continue with remaining nodes
    workflow.add_edge("build_graph", "extract_api")
    workflow.add_edge("extract_api", "extract_models")
    workflow.add_edge("extract_models", "synthesize")
    workflow.add_edge("synthesize", "generate_diagrams")
    workflow.add_edge("generate_diagrams", "generate_output")
    workflow.add_edge("generate_output", END)
    
    # Compile and return
    return workflow.compile()
