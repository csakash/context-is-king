"""Node 4: Process files one by one."""

from pathlib import Path
import json

from ...models.state import AgentState, FileAnalysis
from ...config import LANGUAGE_MAP
from ...core.file_system import read_file_content, get_relative_path
from ...core.chunker import chunk_file_content, merge_chunk_analyses
from ...core.detectors import determine_file_type, determine_layer
from ...services.llm import get_llm, analyze_with_llm_sync


def process_next_file_node(state: AgentState) -> dict:
    """
    Phase 4: Process the next file in the exploration queue.
    
    This node:
    1. Pops next file from queue
    2. Reads content
    3. Chunks if needed (>150 lines)
    4. Classifies (type, language, layer)
    5. Sends to LLM for analysis
    6. Creates FileAnalysis object
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    queue = state.get("exploration_queue", [])
    explored = state.get("explored_files", [])
    files_processed = state.get("files_processed", 0)
    codebase_type = state.get("codebase_type")
    root_path = state["codebase_path"]
    
    # Find next file to process
    next_file = None
    for file_path in queue:
        if file_path not in explored:
            next_file = file_path
            break
    
    if not next_file:
        # No more files to process
        return {
            "current_phase": "files_processed",
            "reasoning_log": ["No more files to process"],
        }
    
    reasoning_log = [f"Processing file {files_processed + 1}: {Path(next_file).name}"]
    
    # Read file content
    file_path = Path(next_file)
    content = read_file_content(file_path)
    
    if content is None:
        # Can't read file, skip it
        return {
            "explored_files": explored + [next_file],
            "errors": [f"Could not read file: {next_file}"],
            "reasoning_log": reasoning_log + ["ERROR: Could not read file"],
        }
    
    # Get file metadata
    relative_path = get_relative_path(next_file, root_path)
    filename = file_path.name
    extension = file_path.suffix.lower()
    language = LANGUAGE_MAP.get(extension, "unknown")
    line_count = len(content.splitlines())
    
    reasoning_log.append(f"Language: {language}, Lines: {line_count}")
    
    # Determine file type and layer
    file_type = determine_file_type(next_file, content)
    layer = determine_layer(next_file, content, codebase_type)
    
    # Chunk the file
    chunks = chunk_file_content(content, next_file)
    reasoning_log.append(f"Chunks: {len(chunks)}")
    
    # Analyze with LLM
    try:
        analysis_result = _analyze_file_with_llm(
            content=content,
            chunks=chunks,
            relative_path=relative_path,
            language=language,
            file_type=file_type,
        )
        reasoning_log.append("LLM analysis complete")
    except Exception as e:
        reasoning_log.append(f"LLM analysis failed: {str(e)}")
        analysis_result = _fallback_analysis(content, language)
    
    # Create FileAnalysis object
    file_analysis = FileAnalysis(
        path=next_file,
        relative_path=relative_path,
        filename=filename,
        extension=extension,
        line_count=line_count,
        chunk_count=len(chunks),
        file_type=file_type,
        language=language,
        layer=layer,
        purpose=analysis_result.get("purpose", "Unknown"),
        imports=analysis_result.get("imports", []),
        exports=analysis_result.get("exports", []),
        dependencies=analysis_result.get("dependencies", []),
        classes=analysis_result.get("classes", []),
        functions=analysis_result.get("functions", []),
        routes=analysis_result.get("routes", []),
        components=analysis_result.get("components", []),
        is_entry_point=analysis_result.get("is_entry_point", False),
        is_config=file_type == "config",
        is_test=file_type == "test",
        chunks=chunks,
    )
    
    return {
        "explored_files": explored + [next_file],
        "files_processed": files_processed + 1,
        "file_analyses": [file_analysis],
        "current_phase": "processing_files",
        "reasoning_log": reasoning_log,
    }


def _analyze_file_with_llm(
    content: str,
    chunks: list,
    relative_path: str,
    language: str,
    file_type: str,
) -> dict:
    """Analyze a file using LLM."""
    llm = get_llm()
    
    # For multi-chunk files, analyze first chunk + summary
    if len(chunks) > 1:
        analysis_content = chunks[0].content
        chunk_note = f"[CHUNKED: Showing chunk 1 of {len(chunks)}]"
    else:
        analysis_content = content
        chunk_note = "[FULL FILE]"
    
    # Limit content size
    analysis_content = analysis_content[:6000]
    
    prompt = f"""Analyze this code file and extract structured information.

File: {relative_path}
Language: {language}
Type: {file_type}
{chunk_note}

```{language}
{analysis_content}
```

Respond with a JSON object containing:
{{
    "purpose": "One sentence describing what this file does",
    "imports": ["list of imported modules/packages"],
    "exports": ["list of exported functions/classes/variables"],
    "dependencies": ["external packages used"],
    "classes": [{{"name": "ClassName", "methods": ["method1", "method2"], "description": "what it does"}}],
    "functions": [{{"name": "funcName", "params": ["param1"], "description": "what it does"}}],
    "routes": [{{"path": "/api/users", "method": "GET", "handler": "getUsers"}}],
    "components": [{{"name": "ComponentName", "props": ["prop1"]}}],
    "is_entry_point": true/false,
    "is_test": true/false
}}

Only include arrays that have actual content. Respond with valid JSON only, no markdown code fences."""

    response = analyze_with_llm_sync(llm, prompt)
    
    # Parse JSON response
    try:
        # Clean up response (remove markdown fences if present)
        response = response.strip()
        if response.startswith("```"):
            response = response.split("```")[1]
            if response.startswith("json"):
                response = response[4:]
        if response.endswith("```"):
            response = response[:-3]
        
        return json.loads(response.strip())
    except json.JSONDecodeError:
        return _fallback_analysis(content, language)


def _fallback_analysis(content: str, language: str) -> dict:
    """Fallback analysis when LLM fails."""
    lines = content.splitlines()
    
    # Basic import detection
    imports = []
    for line in lines[:50]:  # Check first 50 lines
        line = line.strip()
        if language == "python":
            if line.startswith("import ") or line.startswith("from "):
                imports.append(line)
        elif language in ["javascript", "typescript", "javascript_react", "typescript_react"]:
            if line.startswith("import ") or line.startswith("const ") and "require(" in line:
                imports.append(line)
        elif language == "go":
            if line.startswith("import"):
                imports.append(line)
    
    # Basic function detection
    functions = []
    for i, line in enumerate(lines):
        if language == "python" and line.strip().startswith("def "):
            name = line.strip()[4:].split("(")[0]
            functions.append({"name": name, "params": [], "description": ""})
        elif language in ["javascript", "typescript"] and "function " in line:
            parts = line.split("function ")[1].split("(")
            if parts:
                functions.append({"name": parts[0].strip(), "params": [], "description": ""})
    
    return {
        "purpose": "Auto-detected file",
        "imports": imports[:10],
        "exports": [],
        "dependencies": [],
        "classes": [],
        "functions": functions[:20],
        "routes": [],
        "components": [],
        "is_entry_point": False,
        "is_test": False,
    }
