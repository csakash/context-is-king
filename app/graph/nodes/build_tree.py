"""Node 1: Build directory tree."""

from pathlib import Path

from ...models.state import AgentState
from ...config import MAX_FILES_TO_PROCESS
from ...core.file_system import (
    build_directory_tree,
    collect_all_files,
    prioritize_files,
)


def build_directory_tree_node(state: AgentState) -> dict:
    """
    Phase 1: Build complete directory tree and exploration queue.
    
    This mimics what a developer does first - understanding the shape of the codebase.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    codebase_path = state["codebase_path"]
    root_path = Path(codebase_path).resolve()
    
    reasoning_log = [f"Starting directory tree build for: {root_path}"]
    
    # Check path exists
    if not root_path.exists():
        return {
            "errors": [f"Codebase path does not exist: {codebase_path}"],
            "current_phase": "error",
            "reasoning_log": reasoning_log + ["ERROR: Path does not exist"],
        }
    
    if not root_path.is_dir():
        return {
            "errors": [f"Codebase path is not a directory: {codebase_path}"],
            "current_phase": "error",
            "reasoning_log": reasoning_log + ["ERROR: Path is not a directory"],
        }
    
    # Build the tree
    reasoning_log.append("Building directory tree...")
    tree = build_directory_tree(root_path)
    
    if tree is None:
        return {
            "errors": ["Failed to build directory tree"],
            "current_phase": "error",
            "reasoning_log": reasoning_log + ["ERROR: Tree build failed"],
        }
    
    reasoning_log.append(f"Tree built: {tree.file_count} files found")
    
    # Collect all files
    all_files = collect_all_files(tree)
    reasoning_log.append(f"Collected {len(all_files)} files")
    
    # Prioritize files
    exploration_queue = prioritize_files(all_files, str(root_path))
    reasoning_log.append("Files prioritized (README, configs, entry points first)")
    
    # Check if we need to limit
    warnings = []
    if len(exploration_queue) > MAX_FILES_TO_PROCESS:
        warnings.append(
            f"Codebase has {len(all_files)} files. Limiting analysis to {MAX_FILES_TO_PROCESS}."
        )
        exploration_queue = exploration_queue[:MAX_FILES_TO_PROCESS]
        reasoning_log.append(f"Limited to {MAX_FILES_TO_PROCESS} files")
    
    return {
        "directory_tree": tree,
        "exploration_queue": exploration_queue,
        "explored_files": [],
        "total_files": len(exploration_queue),
        "files_processed": 0,
        "current_phase": "tree_built",
        "warnings": warnings,
        "reasoning_log": reasoning_log,
    }
