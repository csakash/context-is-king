# Context King 🤴

> Universal Codebase Understanding Agent

Context King is an AI-powered tool that analyzes any codebase and generates comprehensive architecture documentation. It uses LangGraph and Google Gemini to understand your code structure, identify patterns, and produce detailed markdown documentation.

## Features

- 🔍 **Universal Analysis**: Works with any codebase - frontend, backend, fullstack, mobile, ML, DevOps, and more
- 🏗️ **Architecture Detection**: Automatically identifies architecture patterns (MVC, Clean Architecture, Hexagonal, etc.)
- 📊 **Mermaid Diagrams**: Generates visual diagrams for system architecture, components, and data models
- 📝 **Comprehensive Documentation**: Produces two detailed markdown files:
  - `system_architecture.md` - High-level architecture documentation
  - `agent_analysis.md` - Detailed file-by-file analysis
- 🚀 **FastAPI Server**: REST API for integration with other tools
- 💻 **CLI Support**: Command-line interface for quick analysis

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/context-king.git
cd context-king

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### Usage

#### CLI Mode

```bash
# Analyze a codebase
python -m app.cli /path/to/your/codebase

# Specify output directory
python -m app.cli /path/to/codebase --output /path/to/output

# Start the server
python -m app.cli --serve --port 8000
```

#### API Mode

```bash
# Start the server
uvicorn app.main:app --reload

# Analyze via API
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"codebase_path": "/path/to/your/project"}'
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info |
| `/health` | GET | Health check |
| `/analyze` | POST | Synchronous analysis |
| `/analyze/async` | POST | Asynchronous analysis |
| `/analyze/status/{job_id}` | GET | Check async job status |

## Output Files

### system_architecture.md

Contains:
- Executive summary
- Project classification table
- System architecture diagram (Mermaid)
- Architecture description
- Component diagram
- Data model diagram (if applicable)
- Entry points
- API endpoints
- Modules overview
- Directory structure

### agent_analysis.md

Contains:
- Analysis summary
- Files grouped by architectural layer
- Detailed file-by-file analysis
- Dependency graph summary
- Errors and warnings
- Agent reasoning log

## Configuration

Key settings in `app/config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `CHUNK_SIZE` | 100 | Lines per file chunk |
| `CHUNK_OVERLAP` | 20 | Overlap between chunks |
| `MAX_FILES_TO_PROCESS` | 500 | Maximum files to analyze |
| `MAX_FILE_SIZE_BYTES` | 1MB | Skip files larger than this |

## Supported Codebase Types

- **Frontend**: React, Vue, Angular, Svelte, Next.js, Nuxt.js
- **Backend**: Django, FastAPI, Flask, Express, NestJS, Go, Rust, Spring
- **Fullstack**: Monorepos, T3 Stack, Next.js fullstack
- **Mobile**: React Native, Flutter
- **ML/AI**: PyTorch, TensorFlow, LangChain
- **DevOps**: Terraform, Kubernetes, Docker
- **CLI Tools**: Python, Go

## Architecture

```
context-king/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── cli.py               # CLI entry point
│   ├── config.py            # Configuration
│   ├── models/              # Data models
│   ├── core/                # File system & detection
│   ├── graph/               # LangGraph workflow
│   │   └── nodes/           # Analysis nodes
│   ├── services/            # LLM & analyzer
│   └── api/                 # FastAPI routes
├── requirements.txt
└── .env.example
```

## Requirements

- Python 3.10+
- Google Gemini API key
- 4GB+ RAM recommended for large codebases

## License

MIT

## Contributing

Contributions welcome! Please read our contributing guidelines first.
