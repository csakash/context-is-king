"""Node 9: Generate Mermaid diagrams."""

from ...models.state import AgentState
from ...services.llm import get_llm, analyze_with_llm_sync


def generate_diagrams_node(state: AgentState) -> dict:
    """
    Phase 9: Generate Mermaid diagrams for architecture visualization.
    
    Generates:
    1. System diagram (high-level overview)
    2. Component diagram (module relationships)
    3. ER diagram (data models)
    4. Dependency diagram (file dependencies)
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    reasoning_log = ["Generating Mermaid diagrams..."]
    
    try:
        llm = get_llm()
        
        # Generate system diagram
        system_diagram = _generate_system_diagram(state, llm)
        reasoning_log.append("System diagram generated")
        
        # Generate component diagram
        component_diagram = _generate_component_diagram(state, llm)
        reasoning_log.append("Component diagram generated")
        
        # Generate ER diagram if we have models
        er_diagram = None
        if state.get("database_models"):
            er_diagram = _generate_er_diagram(state, llm)
            reasoning_log.append("ER diagram generated")
        
        # Generate dependency diagram
        dependency_diagram = _generate_dependency_diagram(state)
        reasoning_log.append("Dependency diagram generated")
        
        return {
            "system_diagram": system_diagram,
            "component_diagram": component_diagram,
            "er_diagram": er_diagram,
            "dependency_diagram": dependency_diagram,
            "current_phase": "diagrams_generated",
            "reasoning_log": reasoning_log,
        }
        
    except Exception as e:
        reasoning_log.append(f"Diagram generation failed: {str(e)}")
        return {
            "system_diagram": _fallback_system_diagram(state),
            "component_diagram": None,
            "er_diagram": None,
            "dependency_diagram": None,
            "current_phase": "diagrams_generated",
            "warnings": [f"Diagram generation partially failed: {str(e)}"],
            "reasoning_log": reasoning_log,
        }


def _generate_system_diagram(state: AgentState, llm) -> str:
    """Generate high-level system architecture diagram."""
    modules = state.get("modules", [])
    entry_points = state.get("entry_points", [])
    codebase_type = state.get("codebase_type", "unknown")
    frameworks = state.get("detected_frameworks", [])
    
    prompt = f"""Create a Mermaid flowchart showing the high-level system architecture.

Project Type: {codebase_type}
Frameworks: {frameworks}
Entry Points: {entry_points[:5]}
Modules: {[m.name for m in modules[:10]]}

Create a flowchart (flowchart TD or LR) showing:
- Main components/modules
- How they connect
- External services if any

Use clear labels. Keep it readable (max 15-20 nodes).
Output ONLY the Mermaid code, no explanation or markdown code fences."""

    response = analyze_with_llm_sync(llm, prompt)
    return _clean_mermaid(response)


def _generate_component_diagram(state: AgentState, llm) -> str:
    """Generate component/module relationship diagram."""
    modules = state.get("modules", [])
    dependency_graph = state.get("dependency_graph", {})
    
    if not modules:
        return None
    
    prompt = f"""Create a Mermaid graph showing module relationships.

Modules:
{chr(10).join([f'- {m.name}: {m.purpose[:50]}' for m in modules[:10]])}

Dependencies between modules:
{chr(10).join([f'- {m.name} depends on: {m.dependencies[:3]}' for m in modules[:10] if m.dependencies])}

Create a graph showing how modules depend on each other.
Use flowchart LR or TB format.
Output ONLY the Mermaid code."""

    response = analyze_with_llm_sync(llm, prompt)
    return _clean_mermaid(response)


def _generate_er_diagram(state: AgentState, llm) -> str:
    """Generate entity-relationship diagram."""
    models = state.get("database_models", [])
    
    if not models:
        return None
    
    prompt = f"""Create a Mermaid ER diagram for these database models:

Models:
{chr(10).join([f'- {m.name} (in {m.file_path})' for m in models[:10]])}

Create an erDiagram showing entities and relationships.
Include basic fields if known.
Output ONLY the Mermaid code."""

    response = analyze_with_llm_sync(llm, prompt)
    return _clean_mermaid(response)


def _generate_dependency_diagram(state: AgentState) -> str:
    """Generate file dependency diagram (rule-based, no LLM)."""
    dependency_graph = state.get("dependency_graph", {})
    
    if not dependency_graph:
        return None
    
    # Build simple flowchart from dependencies
    lines = ["flowchart LR"]
    
    # Get top files by dependency count
    dep_counts = {}
    for file_path, deps in dependency_graph.items():
        dep_counts[file_path] = len(deps)
        for dep in deps:
            dep_counts[dep] = dep_counts.get(dep, 0)
    
    # Sort by count and take top 15
    top_files = sorted(dep_counts.keys(), key=lambda x: dep_counts.get(x, 0), reverse=True)[:15]
    
    # Create nodes
    node_ids = {}
    for i, file_path in enumerate(top_files):
        # Clean name for Mermaid
        clean_name = file_path.split("/")[-1].replace(".", "_").replace("-", "_")
        node_id = f"N{i}"
        node_ids[file_path] = node_id
        lines.append(f'    {node_id}["{clean_name}"]')
    
    # Create edges
    for file_path in top_files:
        if file_path not in dependency_graph:
            continue
        source = node_ids.get(file_path)
        if not source:
            continue
        for dep in dependency_graph[file_path]:
            target = node_ids.get(dep)
            if target:
                lines.append(f'    {source} --> {target}')
    
    return "\n".join(lines)


def _clean_mermaid(response: str) -> str:
    """Clean up Mermaid response from LLM."""
    response = response.strip()
    
    # Remove markdown code fences
    if response.startswith("```"):
        lines = response.split("\n")
        # Remove first line (```mermaid)
        lines = lines[1:]
        # Remove last line if it's ``
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        response = "\n".join(lines)
    
    return response.strip()


def _fallback_system_diagram(state: AgentState) -> str:
    """Generate a simple fallback diagram."""
    codebase_type = state.get("codebase_type", "unknown")
    modules = state.get("modules", [])
    
    lines = ["flowchart TD"]
    lines.append(f'    A["{codebase_type.value if hasattr(codebase_type, "value") else codebase_type} Application"]')
    
    for i, module in enumerate(modules[:5]):
        lines.append(f'    M{i}["{module.name}"]')
        lines.append(f'    A --> M{i}')
    
    return "\n".join(lines)
