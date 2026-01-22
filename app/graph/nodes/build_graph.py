"""Node 5: Build dependency graph."""

from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict

from ...models.state import AgentState, ModuleInfo


def build_dependency_graph_node(state: AgentState) -> dict:
    """
    Phase 5: Build a dependency graph from file analyses.
    
    Creates:
    1. File-to-file dependency mapping
    2. Module/package identification
    3. Dependency relationships
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    reasoning_log = ["Building dependency graph..."]
    
    file_analyses = state.get("file_analyses", [])
    root_path = state["codebase_path"]
    
    if not file_analyses:
        return {
            "dependency_graph": {},
            "modules": [],
            "current_phase": "graph_built",
            "reasoning_log": reasoning_log + ["No file analyses to process"],
        }
    
    # Build file-to-file dependency graph
    dependency_graph: Dict[str, List[str]] = {}
    
    # Index files by their module/export names
    file_exports: Dict[str, str] = {}  # export_name -> file_path
    
    for analysis in file_analyses:
        rel_path = analysis.relative_path
        
        # Register exports
        for export in analysis.exports:
            file_exports[export] = rel_path
        
        # Also register by filename without extension
        stem = Path(rel_path).stem
        file_exports[stem] = rel_path
        
        # Initialize dependency list
        dependency_graph[rel_path] = []
    
    # Build dependencies
    for analysis in file_analyses:
        rel_path = analysis.relative_path
        deps = []
        
        for imp in analysis.imports:
            # Try to resolve import to a file
            resolved = _resolve_import(imp, rel_path, file_exports, root_path)
            if resolved and resolved != rel_path:
                deps.append(resolved)
        
        dependency_graph[rel_path] = list(set(deps))
    
    reasoning_log.append(f"Dependency graph built with {len(dependency_graph)} files")
    
    # Identify modules/packages
    modules = _identify_modules(file_analyses, dependency_graph, root_path)
    reasoning_log.append(f"Identified {len(modules)} modules")
    
    return {
        "dependency_graph": dependency_graph,
        "modules": modules,
        "current_phase": "graph_built",
        "reasoning_log": reasoning_log,
    }


def _resolve_import(
    import_stmt: str,
    current_file: str,
    file_exports: Dict[str, str],
    root_path: str,
) -> str:
    """Try to resolve an import statement to a file path."""
    # Clean up import statement
    import_clean = import_stmt.strip()
    
    # Python: from x import y or import x
    if import_clean.startswith("from "):
        parts = import_clean.split()
        if len(parts) >= 2:
            module = parts[1]
    elif import_clean.startswith("import "):
        parts = import_clean.split()
        if len(parts) >= 2:
            module = parts[1].split(",")[0].strip()
        else:
            return ""
    else:
        module = import_clean
    
    # Remove any trailing parts after dot for package imports
    base_module = module.split(".")[0]
    
    # Try to find in exports
    if module in file_exports:
        return file_exports[module]
    if base_module in file_exports:
        return file_exports[base_module]
    
    # Try relative path resolution
    if module.startswith("."):
        current_dir = str(Path(current_file).parent)
        relative_module = module.lstrip(".")
        potential_path = f"{current_dir}/{relative_module}".replace("//", "/")
        if potential_path in file_exports:
            return file_exports[potential_path]
    
    return ""


def _identify_modules(
    file_analyses: list,
    dependency_graph: Dict[str, List[str]],
    root_path: str,
) -> List[ModuleInfo]:
    """Identify logical modules/packages in the codebase."""
    modules = []
    
    # Group files by top-level directory
    dir_files: Dict[str, List] = defaultdict(list)
    
    for analysis in file_analyses:
        rel_path = analysis.relative_path
        parts = rel_path.split("/")
        
        if len(parts) > 1:
            top_dir = parts[0]
        else:
            top_dir = "root"
        
        dir_files[top_dir].append(analysis)
    
    # Create module info for each directory with >1 file
    for dir_name, analyses in dir_files.items():
        if len(analyses) < 1:
            continue
        
        # Determine module purpose from file purposes
        purposes = [a.purpose for a in analyses if a.purpose]
        if purposes:
            module_purpose = purposes[0]  # Use first file's purpose as module purpose
        else:
            module_purpose = f"Contains {len(analyses)} files"
        
        # Determine responsibility from file types
        layers = [a.layer for a in analyses]
        most_common_layer = max(set(layers), key=layers.count) if layers else "unknown"
        
        # Get module dependencies (other modules this depends on)
        module_deps: Set[str] = set()
        for analysis in analyses:
            for dep in dependency_graph.get(analysis.relative_path, []):
                dep_parts = dep.split("/")
                if len(dep_parts) > 1 and dep_parts[0] != dir_name:
                    module_deps.add(dep_parts[0])
        
        # Find dependents (modules that depend on this one)
        module_dependents: Set[str] = set()
        for file_path, deps in dependency_graph.items():
            file_dir = file_path.split("/")[0] if "/" in file_path else "root"
            if file_dir != dir_name:
                for dep in deps:
                    dep_dir = dep.split("/")[0] if "/" in dep else "root"
                    if dep_dir == dir_name:
                        module_dependents.add(file_dir)
        
        # Get public interface (exported items)
        public_interface = []
        for analysis in analyses:
            public_interface.extend(analysis.exports[:5])  # Limit
        
        modules.append(ModuleInfo(
            name=dir_name,
            path=dir_name,
            purpose=module_purpose,
            responsibility=most_common_layer,
            dependencies=list(module_deps),
            dependents=list(module_dependents),
            files=[a.relative_path for a in analyses],
            public_interface=public_interface[:10],
        ))
    
    return modules
