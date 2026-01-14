"""
CodCat LLM Module
=================

LLM integration for consensus code analysis and modification suggestions.
"""

from .llm_api import LLMClient
from .prompts import (
    get_consensus_analysis_prompt,
    get_file_analysis_prompt,
    get_modification_guide_prompt
)

__all__ = [
    'LLMClient',
    'get_consensus_analysis_prompt',
    'get_file_analysis_prompt',
    'get_modification_guide_prompt'
]
