"""Intelligent file chunking for large files."""

from typing import List
import re

from ..config import CHUNK_SIZE, CHUNK_OVERLAP, MAX_FULL_READ
from ..models.state import FileChunk


def find_natural_break(lines: List[str], target_line: int, window: int = 10) -> int:
    """
    Find a natural break point (empty line, function/class definition) near target line.
    
    Args:
        lines: List of file lines
        target_line: Target line number to break near
        window: How many lines to search around target
        
    Returns:
        Best line number to break at
    """
    # Natural break patterns
    break_patterns = [
        r'^\s*$',                          # Empty line
        r'^(def |async def |class )',      # Python function/class
        r'^(function |const |let |var )',  # JavaScript
        r'^(func |type |struct )',         # Go
        r'^(pub fn |fn |impl |struct )',   # Rust
        r'^(public |private |protected )', # Java/C#
        r'^(@|#)',                          # Decorators/Comments
    ]
    
    start = max(0, target_line - window)
    end = min(len(lines), target_line + window)
    
    best_break = target_line
    best_score = -1
    
    for i in range(start, end):
        if i >= len(lines):
            break
            
        line = lines[i]
        score = 0
        
        for pattern in break_patterns:
            if re.match(pattern, line):
                # Prefer breaks closer to target
                distance = abs(i - target_line)
                score = 100 - distance
                break
        
        if score > best_score:
            best_score = score
            best_break = i
    
    return best_break if best_score > 0 else target_line


def chunk_file_content(content: str, file_path: str) -> List[FileChunk]:
    """
    Split file content into manageable chunks for LLM processing.
    
    Strategy:
    - Files under MAX_FULL_READ lines are kept whole
    - Larger files are split into CHUNK_SIZE chunks with CHUNK_OVERLAP overlap
    - Chunks try to break at natural boundaries (functions, classes, empty lines)
    
    Args:
        content: File content as string
        file_path: Path to the file (for metadata)
        
    Returns:
        List of FileChunk objects
    """
    lines = content.splitlines()
    total_lines = len(lines)
    
    # Small files: single chunk
    if total_lines <= MAX_FULL_READ:
        return [
            FileChunk(
                file_path=file_path,
                start_line=1,
                end_line=total_lines,
                content=content,
                chunk_index=0,
                total_chunks=1,
            )
        ]
    
    chunks = []
    current_line = 0
    chunk_index = 0
    
    while current_line < total_lines:
        # Calculate chunk boundaries
        chunk_start = current_line
        chunk_end = min(current_line + CHUNK_SIZE, total_lines)
        
        # Try to find natural break point if not at end
        if chunk_end < total_lines:
            chunk_end = find_natural_break(lines, chunk_end)
        
        # Extract chunk content
        chunk_lines = lines[chunk_start:chunk_end]
        chunk_content = '\n'.join(chunk_lines)
        
        chunks.append(
            FileChunk(
                file_path=file_path,
                start_line=chunk_start + 1,  # 1-indexed
                end_line=chunk_end,
                content=chunk_content,
                chunk_index=chunk_index,
                total_chunks=0,  # Will be updated
            )
        )
        
        chunk_index += 1
        
        # Move to next chunk with overlap
        current_line = max(chunk_end - CHUNK_OVERLAP, current_line + 1)
        
        # Safety check to prevent infinite loops
        if current_line >= chunk_end:
            current_line = chunk_end
    
    # Update total chunks count
    total_chunks = len(chunks)
    for chunk in chunks:
        chunk.total_chunks = total_chunks
    
    return chunks


def merge_chunk_analyses(analyses: List[dict]) -> dict:
    """
    Merge analyses from multiple chunks of the same file.
    
    Args:
        analyses: List of analysis dicts from each chunk
        
    Returns:
        Merged analysis dict
    """
    if not analyses:
        return {}
    
    if len(analyses) == 1:
        return analyses[0]
    
    merged = {
        "purpose": analyses[0].get("purpose", ""),
        "imports": [],
        "exports": [],
        "dependencies": [],
        "classes": [],
        "functions": [],
        "routes": [],
        "components": [],
        "is_entry_point": any(a.get("is_entry_point", False) for a in analyses),
        "is_config": any(a.get("is_config", False) for a in analyses),
        "is_test": any(a.get("is_test", False) for a in analyses),
    }
    
    # Collect unique items from all chunks
    seen_imports = set()
    seen_exports = set()
    seen_deps = set()
    seen_classes = set()
    seen_functions = set()
    
    for analysis in analyses:
        for imp in analysis.get("imports", []):
            if imp not in seen_imports:
                seen_imports.add(imp)
                merged["imports"].append(imp)
        
        for exp in analysis.get("exports", []):
            if exp not in seen_exports:
                seen_exports.add(exp)
                merged["exports"].append(exp)
        
        for dep in analysis.get("dependencies", []):
            if dep not in seen_deps:
                seen_deps.add(dep)
                merged["dependencies"].append(dep)
        
        for cls in analysis.get("classes", []):
            cls_name = cls.get("name", "")
            if cls_name and cls_name not in seen_classes:
                seen_classes.add(cls_name)
                merged["classes"].append(cls)
        
        for func in analysis.get("functions", []):
            func_name = func.get("name", "")
            if func_name and func_name not in seen_functions:
                seen_functions.add(func_name)
                merged["functions"].append(func)
        
        merged["routes"].extend(analysis.get("routes", []))
        merged["components"].extend(analysis.get("components", []))
    
    return merged
