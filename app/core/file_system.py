"""File system operations for codebase exploration."""

from pathlib import Path
from typing import List, Optional, Set
import fnmatch

from ..config import (
    IGNORE_DIRS,
    IGNORE_FILES,
    PRIORITY_FILES,
    LANGUAGE_MAP,
    MAX_FILE_SIZE_BYTES,
)
from ..models.state import DirectoryNode


def should_ignore(path: Path) -> bool:
    """
    Check if a path should be ignored during exploration.
    
    Args:
        path: Path to check
        
    Returns:
        True if path should be ignored
    """
    name = path.name
    
    # Check directory ignores
    if path.is_dir() and name in IGNORE_DIRS:
        return True
    
    # Check file ignores with pattern matching
    if path.is_file():
        for pattern in IGNORE_FILES:
            if fnmatch.fnmatch(name, pattern):
                return True
        
        # Skip files larger than limit
        try:
            if path.stat().st_size > MAX_FILE_SIZE_BYTES:
                return True
        except (OSError, IOError):
            return True
    
    # Skip hidden files/dirs (except important ones)
    important_hidden = {'.env.example', '.github', '.gitlab-ci.yml', '.gitignore'}
    if name.startswith('.') and name not in important_hidden:
        return True
    
    return False


def build_directory_tree(root_path: Path, max_depth: int = 15) -> Optional[DirectoryNode]:
    """
    Recursively build a directory tree structure.
    
    Args:
        root_path: Root directory to start from
        max_depth: Maximum depth to traverse
        
    Returns:
        DirectoryNode representing the tree, or None if path doesn't exist
    """
    if not root_path.exists():
        return None
    
    def _build_tree(path: Path, depth: int = 0) -> Optional[DirectoryNode]:
        if depth > max_depth:
            return None
        
        if should_ignore(path):
            return None
        
        name = path.name
        
        if path.is_file():
            # Get language from extension
            ext = path.suffix.lower()
            language = LANGUAGE_MAP.get(ext, "")
            
            # Try to count lines
            try:
                line_count = len(path.read_text(encoding='utf-8', errors='ignore').splitlines())
            except Exception:
                line_count = 0
            
            return DirectoryNode(
                path=str(path),
                name=name,
                node_type="file",
                children=[],
                file_count=1,
                total_lines=line_count,
                primary_language=language,
            )
        
        elif path.is_dir():
            children = []
            total_files = 0
            total_lines = 0
            language_counts: dict = {}
            
            try:
                for child_path in sorted(path.iterdir()):
                    child_node = _build_tree(child_path, depth + 1)
                    if child_node:
                        children.append(child_node)
                        total_files += child_node.file_count
                        total_lines += child_node.total_lines
                        
                        # Track language distribution
                        if child_node.primary_language:
                            lang = child_node.primary_language
                            language_counts[lang] = language_counts.get(lang, 0) + child_node.file_count
            except PermissionError:
                pass
            
            # Determine primary language
            primary_lang = ""
            if language_counts:
                primary_lang = max(language_counts, key=language_counts.get)
            
            return DirectoryNode(
                path=str(path),
                name=name,
                node_type="directory",
                children=children,
                file_count=total_files,
                total_lines=total_lines,
                primary_language=primary_lang,
            )
        
        return None
    
    return _build_tree(root_path)


def collect_all_files(tree: DirectoryNode) -> List[str]:
    """
    Collect all file paths from a directory tree.
    
    Args:
        tree: DirectoryNode to traverse
        
    Returns:
        List of file paths
    """
    files = []
    
    def _collect(node: DirectoryNode):
        if node.node_type == "file":
            files.append(node.path)
        else:
            for child in node.children:
                _collect(child)
    
    _collect(tree)
    return files


def prioritize_files(files: List[str], root_path: str) -> List[str]:
    """
    Sort files by priority, with important files first.
    
    Args:
        files: List of file paths
        root_path: Root path of the codebase
        
    Returns:
        Sorted list of file paths
    """
    root = Path(root_path)
    priority_queue = []
    regular_queue = []
    
    for file_path in files:
        try:
            rel_path = str(Path(file_path).relative_to(root))
        except ValueError:
            rel_path = file_path
        
        is_priority = False
        for priority_pattern in PRIORITY_FILES:
            # Check if file matches priority pattern
            if rel_path == priority_pattern:
                is_priority = True
                break
            if priority_pattern.endswith('/') and rel_path.startswith(priority_pattern):
                is_priority = True
                break
            if Path(rel_path).name == priority_pattern:
                is_priority = True
                break
        
        if is_priority:
            priority_queue.append(file_path)
        else:
            regular_queue.append(file_path)
    
    return priority_queue + regular_queue


def read_file_content(path: Path) -> Optional[str]:
    """
    Read file content safely with encoding handling.
    
    Args:
        path: Path to the file
        
    Returns:
        File content as string, or None if unreadable
    """
    encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']
    
    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding)
        except (UnicodeDecodeError, UnicodeError):
            continue
        except Exception:
            return None
    
    return None


def render_tree_for_llm(tree: DirectoryNode, indent: int = 0, max_depth: int = 4) -> str:
    """
    Convert directory tree to a readable string format for LLM context.
    
    Args:
        tree: DirectoryNode to render
        indent: Current indentation level
        max_depth: Maximum depth to render
        
    Returns:
        Tree as a formatted string
    """
    result = []
    prefix = "  " * indent
    
    if tree.node_type == "directory":
        dir_info = f"{tree.name}/ ({tree.file_count} files)"
        result.append(f"{prefix}{dir_info}")
        
        if indent < max_depth:
            for child in tree.children:
                result.append(render_tree_for_llm(child, indent + 1, max_depth))
        elif tree.children:
            result.append(f"{prefix}  ... ({len(tree.children)} items)")
    else:
        # File
        lang_suffix = f" [{tree.primary_language}]" if tree.primary_language else ""
        result.append(f"{prefix}{tree.name}{lang_suffix}")
    
    return "\n".join(result)


def get_file_extension(path: str) -> str:
    """Get the file extension from a path."""
    return Path(path).suffix.lower()


def get_relative_path(file_path: str, root_path: str) -> str:
    """Get relative path from root."""
    try:
        return str(Path(file_path).relative_to(Path(root_path)))
    except ValueError:
        return file_path
