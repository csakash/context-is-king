"""Node 10: Generate final output files."""

from datetime import datetime
from pathlib import Path

from ...models.state import AgentState
from ...core.file_system import render_tree_for_llm


def generate_output_files_node(state: AgentState) -> dict:
    """
    Phase 10: Generate the final markdown output files.
    
    Generates:
    1. system_architecture.md - Technical architecture documentation
    2. agent_analysis.md - Detailed file-by-file analysis
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    reasoning_log = ["Generating output files..."]
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    project_name = Path(state["codebase_path"]).name
    
    # Generate system_architecture.md
    system_architecture_md = _generate_system_architecture(state, project_name, timestamp)
    reasoning_log.append("system_architecture.md generated")
    
    # Generate agent_analysis.md
    agent_analysis_md = _generate_agent_analysis(state, project_name, timestamp)
    reasoning_log.append("agent_analysis.md generated")
    
    return {
        "system_architecture_md": system_architecture_md,
        "agent_analysis_md": agent_analysis_md,
        "current_phase": "complete",
        "reasoning_log": reasoning_log,
    }


def _generate_system_architecture(state: AgentState, project_name: str, timestamp: str) -> str:
    """Generate system_architecture.md content."""
    
    # Get codebase type value
    codebase_type = state.get("codebase_type", "Unknown")
    if hasattr(codebase_type, "value"):
        codebase_type = codebase_type.value
    
    arch_pattern = state.get("architecture_pattern", "Unknown")
    if hasattr(arch_pattern, "value"):
        arch_pattern = arch_pattern.value
    
    languages = state.get("detected_languages", ["Unknown"])
    frameworks = state.get("detected_frameworks", ["None detected"])
    
    md = f"""# System Architecture: {project_name}

> Generated on {timestamp} by Context King - Codebase Understanding Agent

---

## Executive Summary

{state.get('executive_summary', 'No summary available.')}

---

## Project Classification

| Attribute | Value |
|-----------|-------|
| **Project Type** | {codebase_type} |
| **Architecture Pattern** | {arch_pattern} |
| **Primary Languages** | {', '.join(languages) if languages else 'Unknown'} |
| **Frameworks** | {', '.join(frameworks) if frameworks else 'None detected'} |
| **Total Files Analyzed** | {state.get('files_processed', 0)} |

---

## System Architecture Diagram

```mermaid
{state.get('system_diagram', 'flowchart TD\\n    A[No diagram available]')}
```

---

## Architecture Description

{state.get('architecture_description', 'No description available.')}

---

"""

    # Add component diagram if available
    if state.get("component_diagram"):
        md += f"""## Component Diagram

```mermaid
{state.get('component_diagram')}
```

---

"""

    # Add ER diagram if available
    if state.get("er_diagram"):
        md += f"""## Data Model Diagram

```mermaid
{state.get('er_diagram')}
```

---

"""

    # Add data flow
    if state.get("data_flow_description"):
        md += f"""## Data Flow

{state.get('data_flow_description')}

---

"""

    # Entry points
    md += """## Entry Points

"""
    entry_points = state.get("entry_points", [])
    if entry_points:
        for entry in entry_points:
            md += f"- `{entry}`\n"
    else:
        md += "_No entry points identified._\n"
    
    md += "\n---\n\n"

    # API Endpoints
    api_endpoints = state.get("api_endpoints", [])
    if api_endpoints:
        md += """## API Endpoints

| Method | Path | Handler | File |
|--------|------|---------|------|
"""
        for endpoint in api_endpoints[:30]:
            md += f"| {endpoint.method} | `{endpoint.path}` | {endpoint.handler_function} | `{endpoint.handler_file}` |\n"
        
        if len(api_endpoints) > 30:
            md += f"\n_...and {len(api_endpoints) - 30} more endpoints_\n"
        
        md += "\n---\n\n"

    # Modules
    modules = state.get("modules", [])
    if modules:
        md += """## Modules

"""
        for module in modules[:20]:
            md += f"""### {module.name}

- **Path**: `{module.path}`
- **Purpose**: {module.purpose}
- **Responsibility**: {module.responsibility}
- **Files**: {len(module.files)}
- **Dependencies**: {', '.join(module.dependencies[:5]) if module.dependencies else 'None'}
- **Public Interface**: {', '.join(module.public_interface[:5]) if module.public_interface else 'N/A'}

"""
        md += "---\n\n"

    # Directory structure
    tree = state.get("directory_tree")
    if tree:
        tree_str = render_tree_for_llm(tree, max_depth=3)
        md += f"""## Directory Structure

```
{tree_str}
```

---

"""

    # Database models
    db_models = state.get("database_models", [])
    if db_models:
        md += """## Database Models

"""
        for model in db_models[:20]:
            md += f"- **{model.name}** (`{model.file_path}`)\n"
        md += "\n---\n\n"

    # Configuration files
    config_files = state.get("config_files", [])
    if config_files:
        md += """## Configuration Files

"""
        for config in config_files:
            md += f"- `{config.get('name', 'unknown')}`\n"
        md += "\n"

    return md


def _generate_agent_analysis(state: AgentState, project_name: str, timestamp: str) -> str:
    """Generate agent_analysis.md content."""
    
    md = f"""# Agent Analysis Report: {project_name}

> Generated on {timestamp} by Context King - Codebase Understanding Agent

---

## Analysis Summary

- **Total Files Scanned**: {state.get('total_files', 0)}
- **Files Successfully Analyzed**: {state.get('files_processed', 0)}
- **Errors Encountered**: {len(state.get('errors', []))}
- **Warnings**: {len(state.get('warnings', []))}

---

## Files by Layer

"""
    
    # Group files by layer
    file_analyses = state.get("file_analyses", [])
    layer_files = {}
    for analysis in file_analyses:
        layer = analysis.layer
        if layer not in layer_files:
            layer_files[layer] = []
        layer_files[layer].append(analysis)
    
    for layer, files in sorted(layer_files.items()):
        md += f"""### {layer.title()} Layer ({len(files)} files)

| File | Language | Lines | Purpose |
|------|----------|-------|---------|
"""
        for f in files[:50]:
            purpose = f.purpose[:60] + "..." if len(f.purpose) > 60 else f.purpose
            md += f"| `{f.relative_path}` | {f.language} | {f.line_count} | {purpose} |\n"
        
        if len(files) > 50:
            md += f"\n_...and {len(files) - 50} more files_\n"
        
        md += "\n"
    
    md += "---\n\n"

    # Detailed file analysis
    md += """## Detailed File Analysis

"""
    
    for analysis in file_analyses[:100]:  # Limit to first 100
        md += f"""### `{analysis.relative_path}`

- **Language**: {analysis.language}
- **Type**: {analysis.file_type}
- **Layer**: {analysis.layer}
- **Lines**: {analysis.line_count} ({analysis.chunk_count} chunk{'s' if analysis.chunk_count > 1 else ''})
- **Purpose**: {analysis.purpose}

"""
        if analysis.classes:
            md += "**Classes:**\n"
            for cls in analysis.classes[:5]:
                cls_name = cls.get("name", "Unknown")
                md += f"- `{cls_name}`\n"
            md += "\n"
        
        if analysis.functions:
            md += "**Functions:**\n"
            for func in analysis.functions[:5]:
                func_name = func.get("name", "Unknown")
                md += f"- `{func_name}`\n"
            md += "\n"
        
        if analysis.imports:
            md += f"**Imports**: {len(analysis.imports)} imports\n\n"
    
    if len(file_analyses) > 100:
        md += f"\n_...and {len(file_analyses) - 100} more files analyzed_\n\n"
    
    md += "---\n\n"

    # Dependency graph summary
    dep_graph = state.get("dependency_graph", {})
    if dep_graph:
        md += f"""## Dependency Graph Summary

- **Total files in graph**: {len(dep_graph)}
- **Total dependencies tracked**: {sum(len(deps) for deps in dep_graph.values())}

"""
        # Most connected files
        dep_counts = [(f, len(d)) for f, d in dep_graph.items() if d]
        dep_counts.sort(key=lambda x: x[1], reverse=True)
        
        if dep_counts:
            md += "### Most Connected Files\n\n"
            for file_path, count in dep_counts[:10]:
                md += f"- `{file_path}`: {count} dependencies\n"
            md += "\n"
        
        md += "---\n\n"

    # Errors
    errors = state.get("errors", [])
    if errors:
        md += """## Errors

"""
        for error in errors:
            md += f"- {error}\n"
        md += "\n---\n\n"

    # Warnings
    warnings = state.get("warnings", [])
    if warnings:
        md += """## Warnings

"""
        for warning in warnings:
            md += f"- {warning}\n"
        md += "\n---\n\n"

    # Reasoning log
    reasoning_log = state.get("reasoning_log", [])
    if reasoning_log:
        md += """## Agent Reasoning Log

```
"""
        for log in reasoning_log[-50:]:  # Last 50 entries
            md += f"{log}\n"
        md += "```\n"

    return md
