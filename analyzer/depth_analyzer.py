"""
Code Depth Analyzer
===================

Analyzes code nesting depth and directory depth within consensus modules.
"""

import os
from pathlib import Path
from typing import Dict, List, Set


class CodeDepthAnalyzer:
    """
    Analyzes code depth metrics for consensus modules.
    
    Measures:
    - Directory depth (folder nesting level)
    - Code nesting depth (bracket/brace nesting in source files)
    """
    
    # Default directories to exclude
    DEFAULT_EXCLUDE = {
        'vendor', 'node_modules', 'test', 'tests', '.git',
        'testdata', 'mock', 'mocks', 'testing', 'testutil',
        '__pycache__', '.pytest_cache'
    }
    
    # Supported code file extensions
    DEFAULT_EXTENSIONS = ['.go', '.rs', '.py', '.js', '.ts', '.sol', '.java']
    
    def __init__(self, config: Dict):
        """
        Initialize the depth analyzer.
        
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
    
    def analyze(self, consensus_path: str) -> Dict:
        """
        Analyze code depth metrics.
        
        Args:
            consensus_path: Path to consensus directory
        
        Returns:
            Dictionary containing:
            - max_directory_depth: Maximum folder nesting level
            - max_nesting_depth: Maximum code nesting depth
            - avg_nesting_depth: Average code nesting depth
            - deepest_files: Files with deepest nesting
            - depth_distribution: Distribution of nesting depths
            - total_files_analyzed: Number of files analyzed
        """
        consensus_path = Path(consensus_path)
        
        max_dir_depth = 0
        nesting_depths: List[int] = []
        deepest_files: List[Dict] = []
        
        for root, dirs, files in os.walk(consensus_path):
            # Filter excluded directories
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            
            # Calculate directory depth (relative to consensus root)
            rel_path = Path(root).relative_to(consensus_path)
            dir_depth = len(rel_path.parts)
            max_dir_depth = max(max_dir_depth, dir_depth)
            
            # Analyze code files
            for file in files:
                if any(file.endswith(ext) for ext in self.code_extensions):
                    file_path = Path(root) / file
                    try:
                        depth = self._analyze_file_nesting(file_path)
                        nesting_depths.append(depth)
                        
                        # Track deeply nested files
                        if depth >= 5:
                            rel_file = file_path.relative_to(consensus_path)
                            deepest_files.append({
                                'path': str(rel_file),
                                'depth': depth
                            })
                    except Exception:
                        pass
        
        # Calculate statistics
        avg_depth = sum(nesting_depths) / len(nesting_depths) if nesting_depths else 0
        max_nesting = max(nesting_depths) if nesting_depths else 0
        
        # Depth distribution
        depth_dist: Dict[int, int] = {}
        for d in nesting_depths:
            depth_dist[d] = depth_dist.get(d, 0) + 1
        
        # Sort deepest files
        deepest_files.sort(key=lambda x: x['depth'], reverse=True)
        
        return {
            'max_directory_depth': max_dir_depth,
            'max_nesting_depth': max_nesting,
            'avg_nesting_depth': round(avg_depth, 2),
            'deepest_files': deepest_files[:10],
            'depth_distribution': depth_dist,
            'total_files_analyzed': len(nesting_depths)
        }
    
    def _analyze_file_nesting(self, file_path: Path) -> int:
        """
        Analyze maximum nesting depth in a source file.
        
        Uses bracket/brace counting to estimate code depth.
        
        Args:
            file_path: Path to source file
            
        Returns:
            Maximum nesting depth found
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception:
            return 0
        
        max_depth = 0
        current_depth = 0
        in_string = False
        string_char = None
        in_comment = False
        prev_char = None
        
        for i, char in enumerate(content):
            # Handle comments
            if not in_string:
                if char == '/' and i + 1 < len(content):
                    next_char = content[i + 1]
                    if next_char == '/':  # Single-line comment
                        continue
                    elif next_char == '*':  # Multi-line comment start
                        in_comment = True
                        continue
                
                if in_comment and prev_char == '*' and char == '/':
                    in_comment = False
                    prev_char = char
                    continue
                
                if in_comment:
                    prev_char = char
                    continue
            
            # Handle strings
            if char in '"\'`' and prev_char != '\\':
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
            
            # Count nesting
            if not in_string and not in_comment:
                if char in '{(':
                    current_depth += 1
                    max_depth = max(max_depth, current_depth)
                elif char in '})':
                    current_depth = max(0, current_depth - 1)
            
            prev_char = char
        
        return max_depth


def get_depth_stats(consensus_path: str, config: Dict) -> Dict:
    """
    Get depth statistics for a consensus module.
    
    Args:
        consensus_path: Path to consensus directory
        config: Configuration dictionary
        
    Returns:
        Depth analysis results
    """
    analyzer = CodeDepthAnalyzer(config)
    return analyzer.analyze(consensus_path)
