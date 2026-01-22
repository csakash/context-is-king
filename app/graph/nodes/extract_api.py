"""Node 6: Extract API endpoints."""

from typing import List
import re

from ...models.state import AgentState, APIEndpoint


def extract_api_schema_node(state: AgentState) -> dict:
    """
    Phase 6: Extract API endpoints from file analyses.
    
    Identifies:
    1. REST endpoints from routes
    2. GraphQL endpoints
    3. RPC endpoints
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    reasoning_log = ["Extracting API endpoints..."]
    
    file_analyses = state.get("file_analyses", [])
    detected_frameworks = state.get("detected_frameworks", [])
    
    endpoints: List[APIEndpoint] = []
    
    for analysis in file_analyses:
        # Get routes from LLM analysis
        for route in analysis.routes:
            endpoints.append(APIEndpoint(
                path=route.get("path", ""),
                method=route.get("method", "GET"),
                handler_file=analysis.relative_path,
                handler_function=route.get("handler", ""),
                description=route.get("description", ""),
            ))
        
        # Additional pattern-based extraction
        content_routes = _extract_routes_from_content(analysis)
        for route in content_routes:
            # Avoid duplicates
            if not any(e.path == route.path and e.method == route.method for e in endpoints):
                endpoints.append(route)
    
    reasoning_log.append(f"Found {len(endpoints)} API endpoints")
    
    return {
        "api_endpoints": endpoints,
        "current_phase": "api_extracted",
        "reasoning_log": reasoning_log,
    }


def _extract_routes_from_content(analysis) -> List[APIEndpoint]:
    """Extract routes from file content using patterns."""
    routes = []
    
    if not analysis.chunks:
        return routes
    
    content = analysis.chunks[0].content if analysis.chunks else ""
    language = analysis.language
    file_path = analysis.relative_path
    
    # FastAPI patterns
    if language == "python":
        fastapi_pattern = r'@(?:app|router)\.(get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)["\']'
        matches = re.findall(fastapi_pattern, content, re.IGNORECASE)
        for method, path in matches:
            routes.append(APIEndpoint(
                path=path,
                method=method.upper(),
                handler_file=file_path,
                handler_function="",
                description="",
            ))
        
        # Flask patterns
        flask_pattern = r'@(?:app|bp|blueprint)\s*\.\s*route\s*\(\s*["\']([^"\']+)["\'](?:.*?methods\s*=\s*\[([^\]]+)\])?'
        matches = re.findall(flask_pattern, content, re.IGNORECASE)
        for path, methods in matches:
            method_list = re.findall(r'["\'](\w+)["\']', methods) if methods else ["GET"]
            for method in method_list:
                routes.append(APIEndpoint(
                    path=path,
                    method=method.upper(),
                    handler_file=file_path,
                    handler_function="",
                    description="",
                ))
        
        # Django URL patterns
        django_pattern = r'path\s*\(\s*["\']([^"\']+)["\']'
        matches = re.findall(django_pattern, content)
        for path in matches:
            routes.append(APIEndpoint(
                path=path,
                method="ALL",
                handler_file=file_path,
                handler_function="",
                description="",
            ))
    
    # Express.js patterns
    elif language in ["javascript", "typescript"]:
        express_pattern = r'(?:app|router)\.(get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)["\']'
        matches = re.findall(express_pattern, content, re.IGNORECASE)
        for method, path in matches:
            routes.append(APIEndpoint(
                path=path,
                method=method.upper(),
                handler_file=file_path,
                handler_function="",
                description="",
            ))
        
        # Next.js API routes (detected from file path)
        if "pages/api/" in file_path or "app/api/" in file_path:
            # Convert file path to API route
            api_path = file_path.replace("pages/api", "/api").replace("app/api", "/api")
            api_path = re.sub(r'/route\.(ts|js)$', '', api_path)
            api_path = re.sub(r'\.(ts|js)$', '', api_path)
            api_path = re.sub(r'/\[([^\]]+)\]', r'/:\1', api_path)  # Convert [id] to :id
            
            routes.append(APIEndpoint(
                path=api_path,
                method="ALL",
                handler_file=file_path,
                handler_function="handler",
                description="Next.js API Route",
            ))
    
    # Go patterns
    elif language == "go":
        go_pattern = r'(?:Handle|HandleFunc)\s*\(\s*["\']([^"\']+)["\']'
        matches = re.findall(go_pattern, content)
        for path in matches:
            routes.append(APIEndpoint(
                path=path,
                method="ALL",
                handler_file=file_path,
                handler_function="",
                description="",
            ))
    
    return routes
