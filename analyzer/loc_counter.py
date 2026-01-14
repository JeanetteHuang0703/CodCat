"""
Lines of Code Counter
=====================

Counts lines of code within consensus modules.
"""

import os
from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict


class LOCCounter:
    """
    Counts lines of code in consensus modules.
    
    Only counts effective code lines (excluding blank lines and comments).
    """
    
    # Default directories to exclude
    DEFAULT_EXCLUDE = {
        'vendor', 'node_modules', 'test', 'tests', '.git',
        'testdata', 'mock', 'mocks', 'testing', 'testutil',
        '__pycache__', '.pytest_cache'
    }
    
    # Supported code file extensions
    DEFAULT_EXTENSIONS = ['.go', '.rs', '.py', '.js', '.ts', '.sol', '.java']
    
    # Extension to language mapping
    LANG_MAP = {
        '.go': 'Go',
        '.rs': 'Rust',
        '.py': 'Python',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.sol': 'Solidity',
        '.java': 'Java',
        '.c': 'C',
        '.cpp': 'C++',
        '.h': 'C/C++ Header',
        '.rb': 'Ruby',
        '.sh': 'Shell'
    }
    
    def __init__(self, config: Dict):
        """
        Initialize the LOC counter.
        
        Args:
            config: Configuration dictionary with analysis settings
        """
        analysis_config = config.get('analysis', {})
        self.exclude_dirs: Set[str] = set(
            analysis_config.get('exclude_dirs', self.DEFAULT_EXCLUDE)
        )
        self.code_extensions: List[str] = analysis_config.get(
            'code_extensions', self.DEFAULT_EXTENSIONS
        )
    
    def count(self, consensus_path: str) -> Dict:
        """
        Count lines of code in the consensus directory.
        
        Args:
            consensus_path: Path to consensus directory
        
        Returns:
            Dictionary containing:
            - total_loc: Total lines of code
            - loc_by_language: LOC grouped by language
            - loc_by_directory: LOC grouped by subdirectory
            - all_files: List of all analyzed files
            - file_count: Number of files analyzed
            - primary_language: Most used language
        """
        consensus_path = Path(consensus_path)
        
        total_loc = 0
        loc_by_lang: Dict[str, int] = defaultdict(int)
        loc_by_dir: Dict[str, int] = defaultdict(int)
        all_files: List[Dict] = []
        file_count = 0
        
        for root, dirs, files in os.walk(consensus_path):
            # Filter excluded directories
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            
            rel_root = Path(root).relative_to(consensus_path)
            
            for file in files:
                ext = Path(file).suffix.lower()
                if ext not in self.code_extensions:
                    continue
                
                file_path = Path(root) / file
                rel_file = str(rel_root / file) if str(rel_root) != '.' else file
                
                try:
                    loc = self._count_file_loc(file_path)
                except Exception:
                    continue
                
                file_count += 1
                total_loc += loc
                
                # Group by language
                lang = self.LANG_MAP.get(ext, ext)
                loc_by_lang[lang] += loc
                
                # Group by top-level subdirectory
                top_dir = str(rel_root).split(os.sep)[0] if str(rel_root) != '.' else 'root'
                loc_by_dir[top_dir] += loc
                
                all_files.append({
                    'path': rel_file,
                    'loc': loc,
                    'language': lang
                })
        
        # Sort files by LOC
        all_files.sort(key=lambda x: x['loc'], reverse=True)
        
        # Determine primary language
        primary_language = 'Unknown'
        if loc_by_lang:
            primary_language = max(loc_by_lang.items(), key=lambda x: x[1])[0]
        
        return {
            'total_loc': total_loc,
            'loc_by_language': dict(loc_by_lang),
            'loc_by_directory': dict(
                sorted(loc_by_dir.items(), key=lambda x: x[1], reverse=True)[:20]
            ),
            'all_files': all_files,
            'file_count': file_count,
            'primary_language': primary_language
        }
    
    def _count_file_loc(self, file_path: Path) -> int:
        """
        Count effective lines of code in a file.
        
        Excludes blank lines and comments.
        
        Args:
            file_path: Path to source file
            
        Returns:
            Number of effective code lines
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception:
            return 0
        
        loc = 0
        in_block_comment = False
        
        for line in lines:
            stripped = line.strip()
            
            # Skip blank lines
            if not stripped:
                continue
            
            # Handle block comments
            if '/*' in stripped:
                in_block_comment = True
            if '*/' in stripped:
                in_block_comment = False
                continue
            if in_block_comment:
                continue
            
            # Skip single-line comments
            if stripped.startswith('//') or stripped.startswith('#') or stripped.startswith('--'):
                continue
            
            loc += 1
        
        return loc


def get_loc_stats(consensus_path: str, config: Dict) -> Dict:
    """
    Get LOC statistics for a consensus module.
    
    Args:
        consensus_path: Path to consensus directory
        config: Configuration dictionary
        
    Returns:
        LOC analysis results
    """
    counter = LOCCounter(config)
    return counter.count(consensus_path)
