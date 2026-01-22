"""Node 8: Synthesize architecture description."""

from ...models.state import AgentState
from ...core.file_system import render_tree_for_llm
from ...services.llm import get_llm, analyze_with_llm_sync


def synthesize_architecture_node(state: AgentState) -> dict:
    """
    Phase 8: Generate comprehensive architecture description using LLM.
    
    Synthesizes:
    1. Executive summary
    2. Architecture description
    3. Component descriptions
    4. Data flow description
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    reasoning_log = ["Synthesizing architecture..."]
    
    try:
        llm = get_llm()
        
        # Build context
        tree = state.get("directory_tree")
        tree_str = render_tree_for_llm(tree) if tree else "No tree available"
        
        file_analyses = state.get("file_analyses", [])
        modules = state.get("modules", [])
        
        # Group files by layer
        layer_files = {}
        for analysis in file_analyses:
            layer = analysis.layer
            if layer not in layer_files:
                layer_files[layer] = []
            layer_files[layer].append({
                "path": analysis.relative_path,
                "purpose": analysis.purpose,
                "type": analysis.file_type,
            })
        
        layer_summaries = ""
        for layer, files in layer_files.items():
            layer_summaries += f"\n### {layer.title()} Layer ({len(files)} files)\n"
            for f in files[:10]:  # Limit per layer
                layer_summaries += f"- {f['path']}: {f['purpose']}\n"
        
        # Synthesis prompt
        synthesis_prompt = f"""You are a senior software architect documenting a codebase.

## Project Information
- Type: {state.get('codebase_type', 'unknown')}
- Architecture Pattern: {state.get('architecture_pattern', 'unknown')}
- Frameworks: {state.get('detected_frameworks', [])}
- Languages: {state.get('detected_languages', [])}
- Total Files: {state.get('total_files', 0)}

## Directory Structure
{tree_str[:2500]}

## README Summary
{(state.get('readme_content') or 'No README')[:2000]}

## Files by Layer
{layer_summaries[:3000]}

## Entry Points
{state.get('entry_points', [])}

## API Endpoints
{len(state.get('api_endpoints', []))} endpoints found

## Database Models
{len(state.get('database_models', []))} models found

## Modules
{[m.name + ': ' + m.purpose[:50] for m in modules[:10]]}

---

Write a comprehensive architecture description with these sections:

1. **Executive Summary** (2-3 sentences): What is this project and what does it do?

2. **Technology Stack**: List all technologies, frameworks, and tools used.

3. **Architecture Overview**: Describe the overall architecture pattern and how the code is organized.

4. **Core Components**: Describe the main modules/packages and their responsibilities.

5. **Data Flow**: How does data flow through the system? From user input to storage and back.

6. **Key Design Decisions**: Notable patterns, conventions, or architectural choices.

7. **External Dependencies**: Important third-party services or libraries.

Be specific and technical. Reference actual file names and components."""

        architecture_description = analyze_with_llm_sync(llm, synthesis_prompt)
        reasoning_log.append("Architecture description generated")
        
        # Generate executive summary
        summary_prompt = f"""Based on this codebase analysis:
- Type: {state.get('codebase_type', 'unknown')}
- Frameworks: {state.get('detected_frameworks', [])}
- Entry points: {state.get('entry_points', [])}
- README: {(state.get('readme_content') or 'None')[:1000]}

Write a 2-3 sentence executive summary of what this project is and does. Be concise and specific."""

        executive_summary = analyze_with_llm_sync(llm, summary_prompt)
        reasoning_log.append("Executive summary generated")
        
        # Generate data flow description
        data_flow_prompt = f"""Describe the data flow in this application:

Type: {state.get('codebase_type', 'unknown')}
API Endpoints: {len(state.get('api_endpoints', []))}
Database Models: {[m.name for m in state.get('database_models', [])][:10]}
Layers: {list(layer_files.keys())}

Describe in 3-4 sentences how data flows through the system."""

        data_flow_description = analyze_with_llm_sync(llm, data_flow_prompt)
        reasoning_log.append("Data flow description generated")
        
        # Generate component descriptions
        component_descriptions = {}
        for module in modules[:5]:  # Limit to top 5 modules
            component_descriptions[module.name] = module.purpose
        
        return {
            "executive_summary": executive_summary,
            "architecture_description": architecture_description,
            "component_descriptions": component_descriptions,
            "data_flow_description": data_flow_description,
            "current_phase": "synthesized",
            "reasoning_log": reasoning_log,
        }
        
    except Exception as e:
        reasoning_log.append(f"Synthesis failed: {str(e)}")
        return {
            "executive_summary": "Unable to generate summary",
            "architecture_description": "Architecture synthesis failed",
            "component_descriptions": {},
            "data_flow_description": "Unable to determine data flow",
            "current_phase": "synthesized",
            "errors": [f"Synthesis error: {str(e)}"],
            "reasoning_log": reasoning_log,
        }
