"""
LLM Prompt Templates
====================

Prompt templates for consensus code analysis.
"""

from typing import Dict, Any, List


def get_consensus_analysis_prompt(analysis_data: Dict[str, Any]) -> str:
    """
    Generate a prompt for consensus modification analysis.
    
    Args:
        analysis_data: Dictionary containing analysis results
        
    Returns:
        Formatted prompt string
    """
    project_type = analysis_data.get('project_type', 'Unknown')
    consensus_algorithm = analysis_data.get('consensus_algorithm', 'Unknown')
    key_files = analysis_data.get('key_files', [])
    interfaces = analysis_data.get('interfaces', [])
    entry_points = analysis_data.get('entry_points', [])
    log_locations = analysis_data.get('log_locations', [])
    loc_stats = analysis_data.get('loc_stats', {})
    depth_stats = analysis_data.get('depth_stats', {})
    
    # Format key files
    files_section = _format_file_list(key_files)
    
    # Format interfaces
    interfaces_section = _format_interface_list(interfaces)
    
    # Format entry points
    entry_section = _format_entry_points(entry_points)
    
    # Format log locations
    log_section = _format_log_locations(log_locations)
    
    prompt = f"""I need help understanding how to modify the consensus module in this blockchain project.

## Project Overview

- **Project Type**: {project_type}
- **Consensus Algorithm**: {consensus_algorithm}
- **Total Lines of Code**: {loc_stats.get('total_loc', 'N/A'):,}
- **Primary Language**: {loc_stats.get('primary_language', 'Unknown')}
- **Max Code Nesting Depth**: {depth_stats.get('max_nesting_depth', 'N/A')}
- **Files Analyzed**: {loc_stats.get('file_count', 'N/A')}

## Key Consensus Files

{files_section}

## Core Interfaces

{interfaces_section}

## Entry Points (Constructors)

{entry_section}

## Logging Locations

{log_section}

## Questions

Please provide detailed guidance on:

1. **Consensus Replacement**
   - How to completely replace the consensus algorithm?
   - What are the main components that need modification?
   - What interfaces must be implemented?

2. **Consensus Modification**
   - How to modify consensus parameters (block time, validators, etc.)?
   - Where are the key configuration points?
   - How to add new consensus rules?

3. **Logging/Monitoring Integration**
   - Where should I add custom logging?
   - How to instrument consensus operations?
   - Best practices for debugging consensus issues?

4. **Testing Recommendations**
   - How to test consensus changes safely?
   - What edge cases should be tested?
   - Recommended testing frameworks?

5. **Risk Assessment**
   - What are the risks of consensus modifications?
   - How to minimize impact on existing functionality?
   - Rollback strategies?

Please be specific with file paths, function names, and code examples where applicable."""

    return prompt


def get_file_analysis_prompt(file_path: str, content: str) -> str:
    """
    Generate a prompt for analyzing a specific file.
    
    Args:
        file_path: Path to the file
        content: File content
        
    Returns:
        Formatted prompt string
    """
    # Truncate content if too long
    max_len = 15000
    if len(content) > max_len:
        content = content[:max_len] + "\n\n... (truncated)"
    
    return f"""Analyze this consensus-related file and identify:

1. Main purpose and responsibilities
2. Key functions and their roles
3. External dependencies
4. Modification points for consensus changes
5. Potential risks when modifying

## File: {file_path}

```
{content}
```

Provide a structured analysis with specific recommendations."""


def get_modification_guide_prompt(
    modification_type: str,
    project_info: Dict[str, Any]
) -> str:
    """
    Generate a prompt for specific modification guidance.
    
    Args:
        modification_type: Type of modification
        project_info: Project information dictionary
        
    Returns:
        Formatted prompt string
    """
    project_type = project_info.get('project_type', 'Unknown')
    consensus_algorithm = project_info.get('consensus_algorithm', 'Unknown')
    
    prompts = {
        'replace': f"""How do I completely replace the consensus algorithm in a {project_type} project?

Current consensus: {consensus_algorithm}

I need:
1. Step-by-step replacement guide
2. Required interface implementations
3. Configuration changes
4. Testing approach
5. Migration strategy""",

        'modify': f"""How do I modify consensus parameters in a {project_type} project?

Current consensus: {consensus_algorithm}

I need:
1. Configuration file locations
2. Runtime parameter changes
3. Hard fork vs soft fork considerations
4. Backward compatibility approach
5. Testing recommendations""",

        'logging': f"""How do I add custom logging to the consensus module in a {project_type} project?

Current consensus: {consensus_algorithm}

I need:
1. Key files for instrumentation
2. Logging best practices
3. Performance considerations
4. Log format recommendations
5. Debugging tips"""
    }
    
    return prompts.get(modification_type, prompts['modify'])


def _format_file_list(files: List[Dict]) -> str:
    """Format a list of files for the prompt."""
    if not files:
        return "No key files identified."
    
    lines = []
    for i, f in enumerate(files[:15], 1):
        path = f.get('path', 'Unknown')
        summary = f.get('summary', '')[:100]
        lines.append(f"{i}. `{path}`")
        if summary:
            lines.append(f"   - {summary}")
    
    return "\n".join(lines)


def _format_interface_list(interfaces: List[Dict]) -> str:
    """Format a list of interfaces for the prompt."""
    if not interfaces:
        return "No interfaces identified."
    
    lines = []
    for i, intf in enumerate(interfaces[:10], 1):
        name = intf.get('name', 'Unknown')
        file = intf.get('file', 'Unknown')
        int_type = intf.get('type', '')
        lines.append(f"{i}. **{name}** ({int_type})")
        lines.append(f"   - File: `{file}`")
    
    return "\n".join(lines)


def _format_entry_points(entry_points: List[Dict]) -> str:
    """Format entry points for the prompt."""
    if not entry_points:
        return "No entry points identified."
    
    lines = []
    for i, ep in enumerate(entry_points[:10], 1):
        func = ep.get('function', 'Unknown')
        file = ep.get('file', 'Unknown')
        desc = ep.get('description', '')
        lines.append(f"{i}. `{func}()` in `{file}`")
        if desc:
            lines.append(f"   - {desc}")
    
    return "\n".join(lines)


def _format_log_locations(log_locations: List[Dict]) -> str:
    """Format log locations for the prompt."""
    if not log_locations:
        return "No logging locations identified."
    
    lines = []
    for i, loc in enumerate(log_locations[:10], 1):
        file = loc.get('file', 'Unknown')
        lines.append(f"{i}. `{file}`")
    
    return "\n".join(lines)
