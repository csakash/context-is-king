"""Node 3: Identify codebase type and architecture pattern."""

from ...models.state import AgentState
from ...models.enums import CodebaseType, ArchitecturePattern
from ...core.file_system import render_tree_for_llm
from ...core.detectors import (
    detect_languages,
    detect_frameworks,
    determine_codebase_type,
)
from ...services.llm import get_llm, analyze_with_llm_sync


def identify_codebase_type_node(state: AgentState) -> dict:
    """
    Phase 3: Identify the codebase type and architecture pattern.
    
    Uses rule-based detection first, then LLM for architecture pattern.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    reasoning_log = ["Identifying codebase type..."]
    
    # Get exploration queue for file analysis
    files = state.get("exploration_queue", [])
    config_files = state.get("config_files", [])
    tree = state.get("directory_tree")
    root_path = state["codebase_path"]
    
    # Detect languages
    detected_languages = list(detect_languages(files))
    reasoning_log.append(f"Languages detected: {detected_languages}")
    
    # Detect frameworks
    detected_frameworks = detect_frameworks(config_files, files, root_path)
    reasoning_log.append(f"Frameworks detected: {detected_frameworks}")
    
    # Determine codebase type
    codebase_type = determine_codebase_type(
        detected_frameworks,
        files,
        config_files
    )
    reasoning_log.append(f"Codebase type: {codebase_type.value}")
    
    # Detect architecture pattern using LLM
    architecture_pattern = ArchitecturePattern.UNKNOWN
    
    try:
        llm = get_llm()
        
        # Build context for LLM
        tree_str = render_tree_for_llm(tree) if tree else "No tree available"
        config_names = [c.get("name", "") for c in config_files]
        
        pattern_prompt = f"""Analyze this codebase structure and identify the architecture pattern.

Directory Structure:
{tree_str[:3000]}

Detected Frameworks: {detected_frameworks}
Detected Languages: {detected_languages}

Config files present: {config_names}

Based on the directory structure and frameworks, what architecture pattern does this codebase follow?

Choose ONE from:
- mvc (Model-View-Controller)
- mvvm (Model-View-ViewModel)  
- clean_architecture (Clean Architecture / Onion)
- hexagonal (Hexagonal / Ports & Adapters)
- microservices (Microservices)
- serverless (Serverless / FaaS)
- monolith (Traditional Monolith)
- modular (Modular Monolith)
- layered (Layered / N-Tier)
- event_driven (Event-Driven)
- unknown (Cannot determine)

Respond with ONLY the pattern name (e.g., "mvc" or "clean_architecture")."""

        response = analyze_with_llm_sync(llm, pattern_prompt)
        pattern_str = response.strip().lower().replace(" ", "_")
        
        # Map to enum
        pattern_map = {
            "mvc": ArchitecturePattern.MVC,
            "mvvm": ArchitecturePattern.MVVM,
            "clean_architecture": ArchitecturePattern.CLEAN,
            "clean": ArchitecturePattern.CLEAN,
            "hexagonal": ArchitecturePattern.HEXAGONAL,
            "microservices": ArchitecturePattern.MICROSERVICES,
            "serverless": ArchitecturePattern.SERVERLESS,
            "monolith": ArchitecturePattern.MONOLITH,
            "modular": ArchitecturePattern.MODULAR,
            "layered": ArchitecturePattern.LAYERED,
            "event_driven": ArchitecturePattern.EVENT_DRIVEN,
        }
        
        architecture_pattern = pattern_map.get(pattern_str, ArchitecturePattern.UNKNOWN)
        reasoning_log.append(f"Architecture pattern (LLM): {architecture_pattern.value}")
        
    except Exception as e:
        reasoning_log.append(f"LLM pattern detection failed: {str(e)}")
        # Try rule-based fallback
        architecture_pattern = _detect_pattern_by_rules(files, config_files)
        reasoning_log.append(f"Architecture pattern (rules): {architecture_pattern.value}")
    
    # Identify entry points
    entry_points = _find_entry_points(files, detected_frameworks, config_files)
    reasoning_log.append(f"Entry points found: {len(entry_points)}")
    
    return {
        "detected_languages": detected_languages,
        "detected_frameworks": detected_frameworks,
        "codebase_type": codebase_type,
        "architecture_pattern": architecture_pattern,
        "entry_points": entry_points,
        "current_phase": "type_identified",
        "reasoning_log": reasoning_log,
    }


def _detect_pattern_by_rules(files: list, config_files: list) -> ArchitecturePattern:
    """Fallback rule-based pattern detection."""
    files_lower = [f.lower() for f in files]
    
    # Check for clean architecture patterns
    if any("domain/" in f or "entities/" in f for f in files_lower):
        if any("usecases/" in f or "application/" in f for f in files_lower):
            return ArchitecturePattern.CLEAN
    
    # Check for hexagonal
    if any("ports/" in f and "adapters/" in f for f in files_lower):
        return ArchitecturePattern.HEXAGONAL
    
    # Check for MVC
    if any("controllers/" in f for f in files_lower):
        if any("models/" in f for f in files_lower):
            return ArchitecturePattern.MVC
    
    # Check for layered
    if any("services/" in f for f in files_lower):
        if any("repositories/" in f or "dao/" in f for f in files_lower):
            return ArchitecturePattern.LAYERED
    
    # Check for modular
    if any("modules/" in f or "packages/" in f for f in files_lower):
        return ArchitecturePattern.MODULAR
    
    return ArchitecturePattern.UNKNOWN


def _find_entry_points(files: list, frameworks: list, config_files: list) -> list:
    """Find likely entry point files."""
    entry_points = []
    
    entry_patterns = [
        "main.py", "app.py", "index.py", "__main__.py", "run.py",
        "main.ts", "index.ts", "app.ts", "server.ts",
        "main.js", "index.js", "app.js", "server.js",
        "main.go", "cmd/main.go",
        "src/main.rs", "src/lib.rs",
        "Main.java", "Application.java",
        "main.dart", "lib/main.dart",
    ]
    
    for file_path in files:
        for pattern in entry_patterns:
            if file_path.endswith(pattern):
                entry_points.append(file_path)
                break
    
    # Check package.json for main/entry
    for config in config_files:
        if config.get("name") == "package.json":
            import json
            try:
                pkg = json.loads(config.get("content", "{}"))
                if "main" in pkg:
                    entry_points.append(pkg["main"])
            except json.JSONDecodeError:
                pass
    
    return list(set(entry_points))
