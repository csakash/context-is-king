"""Configuration constants for the codebase understanding agent."""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ============================================
# API CONFIGURATION
# ============================================
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# ============================================
# CHUNKING SETTINGS
# ============================================
CHUNK_SIZE = 100           # lines per chunk
CHUNK_OVERLAP = 20         # overlap between chunks
MAX_FULL_READ = 150        # files under this read whole

# ============================================
# FILE LIMITS
# ============================================
MAX_FILES_TO_PROCESS = 500  # prevent runaway on huge codebases
MAX_FILE_SIZE_BYTES = 1_000_000  # skip files larger than 1MB

# ============================================
# IGNORE PATTERNS
# ============================================
IGNORE_DIRS = {
    "node_modules", "__pycache__", ".git", ".svn", ".hg",
    ".venv", "venv", "env", ".env", "virtualenv",
    "dist", "build", "out", ".next", ".nuxt", ".output",
    "target", "bin", "obj",
    ".idea", ".vscode", ".vs",
    "coverage", ".nyc_output", "htmlcov",
    ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "vendor", "third_party",
    ".terraform", ".serverless",
    "Pods", ".gradle",
}

IGNORE_FILES = {
    ".DS_Store", "Thumbs.db",
    "*.pyc", "*.pyo", "*.pyd",
    "*.so", "*.dll", "*.dylib",
    "*.log", "*.lock",
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "composer.lock",
    "*.min.js", "*.min.css", "*.map",
    "*.ico", "*.png", "*.jpg", "*.jpeg", "*.gif", "*.svg", "*.webp",
    "*.woff", "*.woff2", "*.ttf", "*.eot",
    "*.pdf", "*.zip", "*.tar", "*.gz",
}

# ============================================
# PRIORITY FILES (processed first)
# ============================================
PRIORITY_FILES = [
    # Documentation
    "README.md", "readme.md", "README.rst", "README.txt",
    "ARCHITECTURE.md", "CONTRIBUTING.md", "CHANGELOG.md",
    "docs/index.md", "docs/README.md",
    
    # Package configs
    "package.json", "pyproject.toml", "Cargo.toml", "go.mod",
    "pom.xml", "build.gradle", "Gemfile", "composer.json",
    "pubspec.yaml",
    
    # App configs
    "tsconfig.json", "vite.config.ts", "next.config.js", "next.config.mjs",
    "webpack.config.js", "rollup.config.js",
    "angular.json", "nuxt.config.js", "svelte.config.js",
    ".env.example", "config.py", "settings.py",
    
    # Entry points
    "main.py", "app.py", "index.py", "__main__.py",
    "main.ts", "index.ts", "app.ts",
    "main.js", "index.js", "app.js", "server.js",
    "main.go", "cmd/main.go",
    "src/main.rs", "src/lib.rs",
    "Main.java", "Application.java",
    
    # Infrastructure
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "Makefile", "justfile",
    ".github/workflows/", "Jenkinsfile", ".gitlab-ci.yml",
]

# ============================================
# LANGUAGE DETECTION BY EXTENSION
# ============================================
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript_react",
    ".ts": "typescript",
    ".tsx": "typescript_react",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".kt": "kotlin",
    ".swift": "swift",
    ".rb": "ruby",
    ".php": "php",
    ".cs": "csharp",
    ".cpp": "cpp",
    ".c": "c",
    ".h": "c_header",
    ".hpp": "cpp_header",
    ".vue": "vue",
    ".svelte": "svelte",
    ".scala": "scala",
    ".dart": "dart",
    ".ex": "elixir",
    ".exs": "elixir",
    ".clj": "clojure",
    ".hs": "haskell",
    ".lua": "lua",
    ".r": "r",
    ".R": "r",
    ".jl": "julia",
    ".sh": "shell",
    ".bash": "shell",
    ".zsh": "shell",
    ".ps1": "powershell",
    ".sql": "sql",
    ".graphql": "graphql",
    ".gql": "graphql",
    ".proto": "protobuf",
    ".tf": "terraform",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".toml": "toml",
    ".xml": "xml",
    ".md": "markdown",
    ".rst": "restructuredtext",
    ".html": "html",
    ".css": "css",
    ".scss": "scss",
    ".sass": "sass",
    ".less": "less",
}

# ============================================
# FRAMEWORK DETECTION INDICATORS
# ============================================
FRONTEND_INDICATORS = {
    "react": ["package.json:react", "jsx", "tsx", "src/App.jsx", "src/App.tsx"],
    "vue": ["package.json:vue", ".vue", "nuxt.config.js", "vite.config.ts"],
    "angular": ["angular.json", "package.json:@angular/core", ".component.ts"],
    "svelte": ["svelte.config.js", ".svelte", "package.json:svelte"],
    "nextjs": ["next.config.js", "next.config.mjs", "pages/", "app/"],
    "vanilla": ["index.html", "style.css", "script.js"],
}

BACKEND_INDICATORS = {
    "django": ["manage.py", "settings.py", "urls.py", "wsgi.py"],
    "fastapi": ["main.py:FastAPI", "requirements.txt:fastapi"],
    "flask": ["app.py:Flask", "requirements.txt:flask"],
    "express": ["package.json:express", "server.js", "app.js"],
    "nestjs": ["nest-cli.json", "package.json:@nestjs/core"],
    "go": ["go.mod", "main.go", "cmd/", "internal/"],
    "rust": ["Cargo.toml", "src/main.rs", "src/lib.rs"],
    "spring": ["pom.xml:spring", "build.gradle:spring", "Application.java"],
    "rails": ["Gemfile:rails", "config/routes.rb", "app/controllers/"],
}

FULLSTACK_INDICATORS = {
    "monorepo": ["packages/", "apps/", "lerna.json", "pnpm-workspace.yaml", "turbo.json"],
    "nextjs_fullstack": ["next.config.js", "prisma/", "api/"],
    "t3_stack": ["package.json:@trpc", "prisma/", "src/server/"],
}

OTHER_INDICATORS = {
    "react_native": ["metro.config.js", "App.tsx", "package.json:react-native"],
    "flutter": ["pubspec.yaml", "lib/main.dart", "android/", "ios/"],
    "ios_native": ["*.xcodeproj", "*.swift", "AppDelegate.swift"],
    "android_native": ["build.gradle", "AndroidManifest.xml", "MainActivity.kt"],
    "ml_project": ["requirements.txt:torch|tensorflow|sklearn", "train.py", "model.py", "notebooks/"],
    "jupyter": ["*.ipynb", "notebooks/"],
    "terraform": ["*.tf", "main.tf", "variables.tf"],
    "kubernetes": ["*.yaml:kind: Deployment", "helm/", "k8s/"],
    "docker": ["Dockerfile", "docker-compose.yml"],
    "cli_python": ["setup.py:console_scripts", "cli.py", "__main__.py"],
    "cli_go": ["cmd/", "main.go:cobra|urfave"],
    "npm_package": ["package.json:main", "src/index.ts", "dist/"],
    "python_package": ["setup.py", "pyproject.toml:build-system", "src/"],
}
