"""
Directory Analyzer
==================

Analyzes directory structure within consensus modules.
"""

import os
from pathlib import Path
from typing import Dict, List, Set


class DirectoryAnalyzer:
    """
    Analyzes directory structure of consensus modules.
    
    Only counts directories within the specified consensus path,
    excluding test directories and vendor folders.
    """
    
    # Default directories to exclude
    DEFAULT_EXCLUDE = {
        'vendor', 'node_modules', 'test', 'tests', '.git', 
        'testdata', 'mock', 'mocks', 'testing', 'testutil',
        '__pycache__', '.pytest_cache'
    }
    
    def __init__(self, config: Dict):
        """
        Initialize the directory analyzer.
        
        Args:
            config: Configuration dictionary with analysis settings
        """
        self.exclude_dirs: Set[str] = set(
            config.get('analysis', {}).get('exclude_dirs', self.DEFAULT_EXCLUDE)
        )
    
    def analyze(self, consensus_path: str) -> Dict:
        """
        Analyze directory structure of the consensus module.
        
        Args:
            consensus_path: Path to consensus directory
        
        Returns:
            Dictionary containing:
            - total_directories: Number of subdirectories
            - directory_tree: Visual tree representation
            - all_directories: List of all directory paths
        """
        consensus_path = Path(consensus_path)
        
        total_dirs = 0
        all_dirs: List[str] = []
        
        for root, dirs, _ in os.walk(consensus_path):
            # Filter excluded directories
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            
            rel_path = Path(root).relative_to(consensus_path)
            
            for d in dirs:
                total_dirs += 1
                dir_path = str(rel_path / d) if str(rel_path) != '.' else d
                all_dirs.append(dir_path)
        
        # Generate directory tree
        tree = self._generate_tree(consensus_path, max_depth=5)
        
        return {
            'total_directories': total_dirs,
            'directory_tree': tree,
            'all_directories': all_dirs
        }
    
    def _generate_tree(
        self, 
        path: Path, 
        prefix: str = "", 
        max_depth: int = 5, 
        current_depth: int = 0
    ) -> str:
        """
        Generate a visual directory tree.
        
        Args:
            path: Root path for tree
            prefix: Current line prefix
            max_depth: Maximum tree depth
            current_depth: Current depth level
            
        Returns:
            String representation of directory tree
        """
        if current_depth >= max_depth:
            return ""
        
        lines: List[str] = []
        
        try:
            entries = sorted(
                path.iterdir(), 
                key=lambda x: (x.is_file(), x.name.lower())
            )
        except PermissionError:
            return ""
        
        # Filter excluded directories
        entries = [e for e in entries if e.name not in self.exclude_dirs]
        
        # Limit entries per level
        max_entries = 25
        truncated = len(entries) > max_entries
        if truncated:
            entries = entries[:max_entries]
        
        for i, entry in enumerate(entries):
            is_last = (i == len(entries) - 1) and not truncated
            connector = "└── " if is_last else "├── "
            
            if entry.is_dir():
                lines.append(f"{prefix}{connector}{entry.name}/")
                extension = "    " if is_last else "│   "
                subtree = self._generate_tree(
                    entry, prefix + extension, max_depth, current_depth + 1
                )
                if subtree:
                    lines.append(subtree)
            else:
                lines.append(f"{prefix}{connector}{entry.name}")
        
        if truncated:
            lines.append(f"{prefix}└── ... (more files)")
        
        return "\n".join(lines)


def get_directory_stats(consensus_path: str, config: Dict) -> Dict:
    """
    Get directory statistics for a consensus module.
    
    Args:
        consensus_path: Path to consensus directory
        config: Configuration dictionary
        
    Returns:
        Directory analysis results
    """
    analyzer = DirectoryAnalyzer(config)
    return analyzer.analyze(consensus_path)
