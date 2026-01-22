"""Framework and language detection utilities."""

from pathlib import Path
from typing import List, Set, Dict, Any
import json
import re

from ..config import (
    LANGUAGE_MAP,
    FRONTEND_INDICATORS,
    BACKEND_INDICATORS,
    FULLSTACK_INDICATORS,
    OTHER_INDICATORS,
)
from ..models.enums import CodebaseType


def detect_languages(files: List[str]) -> Set[str]:
    """
    Detect programming languages used in the codebase.
    
    Args:
        files: List of file paths
        
    Returns:
        Set of detected language names
    """
    languages = set()
    
    for file_path in files:
        ext = Path(file_path).suffix.lower()
        if ext in LANGUAGE_MAP:
            languages.add(LANGUAGE_MAP[ext])
    
    # Consolidate related languages
    # e.g., javascript_react -> javascript
    consolidated = set()
    for lang in languages:
        if lang.endswith('_react'):
            consolidated.add(lang.replace('_react', ''))
            consolidated.add('react')
        else:
            consolidated.add(lang)
    
    return consolidated


def detect_frameworks(
    config_files: List[Dict[str, Any]],
    files: List[str],
    root_path: str
) -> List[str]:
    """
    Detect frameworks used in the codebase.
    
    Args:
        config_files: List of config file dicts with 'name' and 'content' keys
        files: List of all file paths
        root_path: Root path of the codebase
        
    Returns:
        List of detected framework names
    """
    frameworks = []
    root = Path(root_path)
    
    # Get relative paths for file checking
    rel_files = []
    for f in files:
        try:
            rel_files.append(str(Path(f).relative_to(root)))
        except ValueError:
            rel_files.append(f)
    
    # Build lookup for config contents
    config_lookup = {}
    for config in config_files:
        name = config.get("name", "")
        content = config.get("content", "")
        config_lookup[name] = content
    
    # Check package.json for Node.js projects
    if "package.json" in config_lookup:
        try:
            pkg = json.loads(config_lookup["package.json"])
            deps = {}
            deps.update(pkg.get("dependencies", {}))
            deps.update(pkg.get("devDependencies", {}))
            
            # Check for specific packages
            package_framework_map = {
                "react": "React",
                "react-native": "React Native",
                "vue": "Vue.js",
                "@vue/cli": "Vue.js",
                "@angular/core": "Angular",
                "svelte": "Svelte",
                "next": "Next.js",
                "nuxt": "Nuxt.js",
                "express": "Express.js",
                "@nestjs/core": "NestJS",
                "fastify": "Fastify",
                "koa": "Koa",
                "@trpc/server": "tRPC",
                "prisma": "Prisma",
                "drizzle-orm": "Drizzle",
                "tailwindcss": "Tailwind CSS",
                "jest": "Jest",
                "vitest": "Vitest",
                "playwright": "Playwright",
                "cypress": "Cypress",
                "electron": "Electron",
                "gatsby": "Gatsby",
                "remix": "Remix",
                "astro": "Astro",
            }
            
            for pkg_name, framework in package_framework_map.items():
                if pkg_name in deps:
                    frameworks.append(framework)
        except (json.JSONDecodeError, KeyError):
            pass
    
    # Check requirements.txt for Python projects
    if "requirements.txt" in config_lookup:
        reqs = config_lookup["requirements.txt"].lower()
        python_framework_map = {
            "django": "Django",
            "flask": "Flask",
            "fastapi": "FastAPI",
            "starlette": "Starlette",
            "tornado": "Tornado",
            "aiohttp": "aiohttp",
            "celery": "Celery",
            "sqlalchemy": "SQLAlchemy",
            "alembic": "Alembic",
            "pytest": "pytest",
            "pydantic": "Pydantic",
            "langchain": "LangChain",
            "langgraph": "LangGraph",
            "torch": "PyTorch",
            "tensorflow": "TensorFlow",
            "scikit-learn": "scikit-learn",
            "pandas": "pandas",
            "numpy": "NumPy",
            "streamlit": "Streamlit",
            "gradio": "Gradio",
        }
        
        for pkg_name, framework in python_framework_map.items():
            if pkg_name in reqs:
                frameworks.append(framework)
    
    # Check pyproject.toml
    if "pyproject.toml" in config_lookup:
        toml_content = config_lookup["pyproject.toml"].lower()
        if "poetry" in toml_content:
            frameworks.append("Poetry")
        if "hatch" in toml_content:
            frameworks.append("Hatch")
    
    # Check for specific config files
    config_framework_map = {
        "next.config.js": "Next.js",
        "next.config.mjs": "Next.js",
        "next.config.ts": "Next.js",
        "nuxt.config.js": "Nuxt.js",
        "nuxt.config.ts": "Nuxt.js",
        "vite.config.js": "Vite",
        "vite.config.ts": "Vite",
        "angular.json": "Angular",
        "svelte.config.js": "Svelte",
        "astro.config.mjs": "Astro",
        "remix.config.js": "Remix",
        "nest-cli.json": "NestJS",
        "Cargo.toml": "Rust/Cargo",
        "go.mod": "Go Modules",
        "Gemfile": "Ruby/Bundler",
        "composer.json": "PHP/Composer",
        "pubspec.yaml": "Flutter/Dart",
        "pom.xml": "Maven",
        "build.gradle": "Gradle",
        "Dockerfile": "Docker",
        "docker-compose.yml": "Docker Compose",
        "docker-compose.yaml": "Docker Compose",
        "terraform.tf": "Terraform",
        "main.tf": "Terraform",
        "serverless.yml": "Serverless Framework",
    }
    
    for config_name, framework in config_framework_map.items():
        if config_name in [c.get("name", "") for c in config_files]:
            if framework not in frameworks:
                frameworks.append(framework)
    
    # Check directory structure
    dir_framework_map = {
        "pages/": "Next.js/Nuxt.js",
        "app/": "Next.js App Router",
        "prisma/": "Prisma",
        "drizzle/": "Drizzle",
        "helm/": "Helm",
        "k8s/": "Kubernetes",
        ".github/workflows/": "GitHub Actions",
    }
    
    for dir_pattern, framework in dir_framework_map.items():
        for rel_file in rel_files:
            if rel_file.startswith(dir_pattern):
                if framework not in frameworks:
                    frameworks.append(framework)
                break
    
    return list(set(frameworks))


def determine_codebase_type(
    frameworks: List[str],
    files: List[str],
    config_files: List[Dict[str, Any]]
) -> CodebaseType:
    """
    Determine the overall type of codebase.
    
    Args:
        frameworks: List of detected frameworks
        files: List of all file paths
        config_files: List of config file dicts
        
    Returns:
        CodebaseType enum value
    """
    frameworks_lower = [f.lower() for f in frameworks]
    
    # Check for monorepo indicators
    config_names = [c.get("name", "") for c in config_files]
    monorepo_indicators = ["lerna.json", "pnpm-workspace.yaml", "turbo.json"]
    if any(ind in config_names for ind in monorepo_indicators):
        return CodebaseType.MONOREPO
    
    # Check for fullstack
    has_frontend = any(f in frameworks_lower for f in [
        "react", "vue.js", "angular", "svelte", "next.js", "nuxt.js"
    ])
    has_backend = any(f in frameworks_lower for f in [
        "express.js", "nestjs", "fastapi", "django", "flask", "fastify"
    ])
    has_db = any(f in frameworks_lower for f in ["prisma", "drizzle", "sqlalchemy"])
    
    if has_frontend and (has_backend or has_db):
        return CodebaseType.FULLSTACK
    
    # Check for mobile
    mobile_frameworks = ["react native", "flutter/dart", "flutter"]
    if any(mf in frameworks_lower for mf in mobile_frameworks):
        return CodebaseType.MOBILE
    
    # Check for ML
    ml_frameworks = ["pytorch", "tensorflow", "scikit-learn", "langchain", "langgraph"]
    if any(ml in frameworks_lower for ml in ml_frameworks):
        return CodebaseType.ML
    
    # Check for DevOps
    devops_indicators = ["terraform", "kubernetes", "helm", "docker"]
    if any(d in frameworks_lower for d in devops_indicators):
        # Only if it's the primary focus
        if not has_frontend and not has_backend:
            return CodebaseType.DEVOPS
    
    # Check for frontend
    frontend_frameworks = ["react", "vue.js", "angular", "svelte", "next.js", "nuxt.js", "astro"]
    if any(f in frameworks_lower for f in frontend_frameworks):
        return CodebaseType.FRONTEND
    
    # Check for backend
    backend_frameworks = ["express.js", "nestjs", "fastapi", "django", "flask", "fastify", "go modules", "rust/cargo"]
    if any(b in frameworks_lower for b in backend_frameworks):
        return CodebaseType.BACKEND
    
    # Check for library/package
    library_indicators = ["npm_package", "python_package"]
    # Check if primarily exporting modules
    file_names = [Path(f).name for f in files]
    if "setup.py" in file_names or "pyproject.toml" in config_names:
        # Check if it's a library (has src/ but no main app structure)
        has_src = any("src/" in f or "/src/" in f for f in files)
        if has_src and not has_frontend and not has_backend:
            return CodebaseType.LIBRARY
    
    # Check for CLI
    cli_patterns = ["cli.py", "__main__.py", "cmd/"]
    for f in files:
        if any(p in f for p in cli_patterns):
            return CodebaseType.CLI
    
    return CodebaseType.UNKNOWN


def determine_file_type(path: str, content: str) -> str:
    """
    Classify a file by its type.
    
    Args:
        path: File path
        content: File content
        
    Returns:
        File type: "source", "config", "test", "doc", "asset", "build"
    """
    name = Path(path).name.lower()
    ext = Path(path).suffix.lower()
    
    # Documentation files
    doc_extensions = {".md", ".rst", ".txt", ".adoc"}
    doc_names = {"readme", "changelog", "contributing", "license", "authors"}
    if ext in doc_extensions:
        return "doc"
    if any(d in name for d in doc_names):
        return "doc"
    
    # Config files
    config_patterns = [
        "config", ".json", ".yaml", ".yml", ".toml", ".ini", ".env",
        "package.json", "tsconfig", "webpack", "vite", "rollup",
        ".eslint", ".prettier", "jest.config", "vitest.config",
        "dockerfile", "docker-compose", "makefile", "justfile",
        ".gitignore", ".dockerignore",
    ]
    if any(p in name for p in config_patterns):
        return "config"
    
    # Test files
    test_patterns = ["test_", "_test.", ".test.", ".spec.", "tests/", "__tests__/"]
    if any(p in path.lower() for p in test_patterns):
        return "test"
    
    # Build/generated files
    build_patterns = ["dist/", "build/", "out/", ".d.ts", ".min."]
    if any(p in path.lower() for p in build_patterns):
        return "build"
    
    # Asset files
    asset_extensions = {
        ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico",
        ".woff", ".woff2", ".ttf", ".eot",
        ".mp3", ".mp4", ".wav", ".webm",
    }
    if ext in asset_extensions:
        return "asset"
    
    # Default to source
    return "source"


def determine_layer(path: str, content: str, codebase_type: CodebaseType) -> str:
    """
    Determine the architectural layer of a file.
    
    Args:
        path: File path
        content: File content
        codebase_type: Type of codebase
        
    Returns:
        Layer: "presentation", "business", "data", "infrastructure", "unknown"
    """
    path_lower = path.lower()
    content_lower = content.lower() if content else ""
    
    # Presentation layer patterns
    presentation_patterns = [
        "components/", "pages/", "views/", "screens/", "ui/",
        "templates/", "layouts/", ".vue", ".svelte", ".jsx", ".tsx",
        "controller", "handler", "route", "endpoint",
    ]
    if any(p in path_lower for p in presentation_patterns):
        return "presentation"
    
    # Data layer patterns
    data_patterns = [
        "models/", "entities/", "schemas/", "database/", "db/",
        "repositories/", "dao/", "prisma/", "migrations/",
        "sqlalchemy", "orm", "model.py", "entity",
    ]
    if any(p in path_lower for p in data_patterns):
        return "data"
    
    # Infrastructure patterns
    infra_patterns = [
        "infrastructure/", "infra/", "config/", "utils/", "helpers/",
        "middleware/", "plugins/", "adapters/", "drivers/",
        "docker", "terraform", "k8s", "deploy",
    ]
    if any(p in path_lower for p in infra_patterns):
        return "infrastructure"
    
    # Business logic patterns
    business_patterns = [
        "services/", "usecases/", "domain/", "core/", "logic/",
        "business/", "application/", "interactors/",
    ]
    if any(p in path_lower for p in business_patterns):
        return "business"
    
    # Content-based detection
    if "import react" in content_lower or "from react" in content_lower:
        return "presentation"
    if "@entity" in content_lower or "@table" in content_lower:
        return "data"
    if "class service" in content_lower or "def service" in content_lower:
        return "business"
    
    return "unknown"
