"""Node 2: Extract orientation documents."""

from pathlib import Path
from typing import Dict, Any, List

from ...models.state import AgentState
from ...core.file_system import read_file_content


# Orientation files to look for
README_FILES = [
    "README.md", "readme.md", "README.rst", "README.txt",
    "README", "Readme.md",
]

DOC_FILES = [
    "ARCHITECTURE.md", "CONTRIBUTING.md", "CHANGELOG.md",
    "DESIGN.md", "DEVELOPMENT.md", "SETUP.md",
    "docs/README.md", "docs/index.md", "docs/architecture.md",
]

CONFIG_FILES = [
    # Package managers
    "package.json", "pyproject.toml", "Cargo.toml", "go.mod",
    "pom.xml", "build.gradle", "Gemfile", "composer.json",
    "pubspec.yaml", "requirements.txt", "setup.py",
    
    # App configs
    "tsconfig.json", "vite.config.ts", "vite.config.js",
    "next.config.js", "next.config.mjs", "next.config.ts",
    "webpack.config.js", "rollup.config.js",
    "angular.json", "nuxt.config.js", "nuxt.config.ts",
    "svelte.config.js", "astro.config.mjs",
    "nest-cli.json",
    
    # Environment
    ".env.example", ".env.sample",
    
    # Infrastructure
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "Makefile", "justfile",
    ".github/workflows/ci.yml", ".github/workflows/main.yml",
    "Jenkinsfile", ".gitlab-ci.yml",
    
    # Linting/Formatting
    ".eslintrc.js", ".eslintrc.json", ".prettierrc",
    "pyproject.toml", ".flake8", "ruff.toml",
]


def extract_orientation_node(state: AgentState) -> dict:
    """
    Phase 2: Extract README, configs, and documentation files.
    
    These provide crucial context before analyzing code.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    root = Path(state["codebase_path"])
    reasoning_log = ["Extracting orientation documents..."]
    
    # Find and read README
    readme_content = None
    for readme_name in README_FILES:
        readme_path = root / readme_name
        if readme_path.exists():
            readme_content = read_file_content(readme_path)
            if readme_content:
                reasoning_log.append(f"Found README: {readme_name}")
                break
    
    if not readme_content:
        reasoning_log.append("No README found")
    
    # Find and read config files
    config_files: List[Dict[str, Any]] = []
    for config_name in CONFIG_FILES:
        config_path = root / config_name
        if config_path.exists():
            content = read_file_content(config_path)
            if content:
                config_files.append({
                    "name": config_name,
                    "path": str(config_path),
                    "content": content[:10000],  # Limit content size
                })
                reasoning_log.append(f"Found config: {config_name}")
    
    reasoning_log.append(f"Total config files found: {len(config_files)}")
    
    # Find documentation files
    documentation_files: List[str] = []
    for doc_name in DOC_FILES:
        doc_path = root / doc_name
        if doc_path.exists():
            documentation_files.append(str(doc_path))
            reasoning_log.append(f"Found doc: {doc_name}")
    
    # Also check docs/ directory
    docs_dir = root / "docs"
    if docs_dir.exists() and docs_dir.is_dir():
        for doc_file in docs_dir.glob("*.md"):
            if str(doc_file) not in documentation_files:
                documentation_files.append(str(doc_file))
        reasoning_log.append(f"Found {len(list(docs_dir.glob('*.md')))} docs in docs/")
    
    return {
        "readme_content": readme_content,
        "config_files": config_files,
        "documentation_files": documentation_files,
        "current_phase": "orientation_extracted",
        "reasoning_log": reasoning_log,
    }
