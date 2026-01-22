#!/usr/bin/env python3
"""CLI entry point for Context King."""

import sys
import argparse
from pathlib import Path


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Context King - Universal Codebase Understanding Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m app.cli /path/to/codebase
  python -m app.cli /path/to/codebase --output /path/to/output
  python -m app.cli /path/to/codebase --serve
        """
    )
    
    parser.add_argument(
        "codebase_path",
        nargs="?",
        help="Path to the codebase to analyze"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Output directory for generated files (defaults to codebase directory)"
    )
    
    parser.add_argument(
        "--serve", "-s",
        action="store_true",
        help="Start the FastAPI server instead of analyzing"
    )
    
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=8000,
        help="Port for the server (default: 8000)"
    )
    
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host for the server (default: 0.0.0.0)"
    )
    
    args = parser.parse_args()
    
    if args.serve:
        # Start the server
        import uvicorn
        from app.main import app
        
        print(f"🚀 Starting Context King server on http://{args.host}:{args.port}")
        print(f"📚 API docs available at http://{args.host}:{args.port}/docs")
        uvicorn.run(app, host=args.host, port=args.port)
        
    elif args.codebase_path:
        # Run analysis
        from app.services.analyzer import CodebaseAnalyzer
        
        codebase_path = Path(args.codebase_path).resolve()
        
        if not codebase_path.exists():
            print(f"❌ Error: Path does not exist: {codebase_path}")
            sys.exit(1)
        
        if not codebase_path.is_dir():
            print(f"❌ Error: Path is not a directory: {codebase_path}")
            sys.exit(1)
        
        print(f"🔍 Analyzing codebase: {codebase_path}")
        print("=" * 50)
        
        analyzer = CodebaseAnalyzer()
        
        try:
            arch_path, analysis_path = analyzer.analyze(
                str(codebase_path),
                output_dir=args.output
            )
            
            print("\n" + "=" * 50)
            print("✅ Analysis complete!")
            print(f"📄 Architecture: {arch_path}")
            print(f"📄 Analysis: {analysis_path}")
            
        except Exception as e:
            print(f"❌ Analysis failed: {str(e)}")
            sys.exit(1)
    
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
