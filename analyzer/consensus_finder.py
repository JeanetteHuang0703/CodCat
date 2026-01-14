"""
Consensus Module Finder
=======================

Identifies and locates consensus modules in blockchain projects.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Set


class ConsensusFinder:
    """
    Finds and analyzes consensus modules in blockchain projects.
    
    Supports detection of:
    - Consensus directory location
    - Consensus algorithm type
    - Key consensus files and interfaces
    """
    
    # Known consensus paths for popular projects
    KNOWN_PATHS = {
        'go-ethereum': [
            'consensus/',
            'consensus/clique/',
            'consensus/ethash/',
            'consensus/beacon/',
        ],
        'tendermint': [
            'consensus/',
            'state/',
        ],
        'fabric': [
            'orderer/consensus/',
            'orderer/consensus/etcdraft/',
        ],
        'cosmos-sdk': [
            'x/staking/',
            'x/slashing/',
        ],
    }
    
    # Consensus algorithm patterns
    ALGORITHM_PATTERNS = {
        'ethash': 'Proof of Work (Ethash)',
        'clique': 'Proof of Authority (Clique)',
        'beacon': 'Proof of Stake (Beacon/Casper)',
        'pbft': 'PBFT',
        'raft': 'Raft',
        'tendermint': 'Tendermint BFT',
        'hotstuff': 'HotStuff',
        'pow': 'Proof of Work',
        'pos': 'Proof of Stake',
        'dpos': 'Delegated Proof of Stake',
    }
    
    def __init__(self, config: Dict):
        """
        Initialize the consensus finder.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        analysis_config = config.get('analysis', {})
        self.exclude_dirs: Set[str] = set(analysis_config.get('exclude_dirs', []))
        self.consensus_keywords: List[str] = analysis_config.get('consensus_keywords', [])
    
    def find_consensus_module(self, repo_path: str) -> Dict:
        """
        Find and analyze the consensus module in a repository.
        
        Args:
            repo_path: Path to repository
        
        Returns:
            Dictionary containing:
            - project_type: Detected project type
            - consensus_root: Consensus directory path
            - consensus_algorithm: Detected algorithm(s)
            - key_files: Important consensus files
            - interfaces: Key interfaces
            - entry_points: Constructor/init functions
            - config_files: Configuration files
            - log_locations: Files with logging
        """
        repo_path = Path(repo_path)
        
        project_type = self._detect_project_type(repo_path)
        consensus_root = self._find_consensus_root(repo_path)
        consensus_algorithm = self._detect_consensus_algorithm(repo_path)
        key_files = self._find_key_files(repo_path, consensus_root)
        interfaces = self._find_interfaces(repo_path, consensus_root)
        entry_points = self._find_entry_points(repo_path)
        config_files = self._find_config_files(repo_path)
        log_locations = self._find_log_locations(repo_path, consensus_root)
        
        return {
            'project_type': project_type,
            'consensus_root': str(consensus_root) if consensus_root else None,
            'consensus_algorithm': consensus_algorithm,
            'key_files': key_files,
            'interfaces': interfaces,
            'entry_points': entry_points,
            'config_files': config_files,
            'log_locations': log_locations
        }
    
    def _detect_project_type(self, repo_path: Path) -> str:
        """Detect the blockchain project type."""
        # Check for known project patterns
        if (repo_path / 'consensus' / 'ethash').exists():
            return 'go-ethereum'
        if (repo_path / 'tendermint').exists():
            return 'tendermint'
        if (repo_path / 'consensus' / 'replay.go').exists():
            return 'tendermint'
        if (repo_path / 'orderer').exists():
            return 'hyperledger-fabric'
        if (repo_path / 'x' / 'staking').exists():
            return 'cosmos-sdk'
        if (repo_path / 'substrate').exists():
            return 'polkadot-substrate'
        
        # Check go.mod for clues
        go_mod = repo_path / 'go.mod'
        if go_mod.exists():
            try:
                content = go_mod.read_text()
                if 'ethereum' in content.lower():
                    return 'ethereum-based'
                if 'tendermint' in content.lower():
                    return 'tendermint-based'
                if 'cosmos' in content.lower():
                    return 'cosmos-based'
            except Exception:
                pass
        
        # Check Cargo.toml for Rust projects
        cargo_toml = repo_path / 'Cargo.toml'
        if cargo_toml.exists():
            try:
                content = cargo_toml.read_text()
                if 'substrate' in content.lower():
                    return 'substrate-based'
                if 'solana' in content.lower():
                    return 'solana-based'
            except Exception:
                pass
        
        return 'unknown'
    
    def _find_consensus_root(self, repo_path: Path) -> Optional[Path]:
        """Find the consensus module root directory."""
        common_paths = [
            'consensus',
            'core/consensus',
            'eth/consensus',
            'protocol/consensus',
            'src/consensus',
            'chain/consensus',
            'orderer/consensus',
            'beacon-chain',
        ]
        
        for p in common_paths:
            path = repo_path / p
            if path.exists() and path.is_dir():
                return path.relative_to(repo_path)
        
        return None
    
    def _detect_consensus_algorithm(self, repo_path: Path) -> str:
        """Detect the consensus algorithm(s) used."""
        detected: List[str] = []
        
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            
            for name in dirs + files:
                name_lower = name.lower()
                for algo, desc in self.ALGORITHM_PATTERNS.items():
                    if algo in name_lower and desc not in detected:
                        detected.append(desc)
        
        return ', '.join(detected) if detected else 'Unknown'
    
    def _find_key_files(
        self, 
        repo_path: Path, 
        consensus_root: Optional[Path]
    ) -> List[Dict]:
        """Find key consensus-related files."""
        key_files: List[Dict] = []
        
        key_patterns = [
            '*consensus*.go', '*consensus*.rs',
            '*engine*.go', '*engine*.rs',
            '*validator*.go', '*validator*.rs',
            '*block*.go', '*header*.go',
            '*vote*.go', '*proposal*.go',
        ]
        
        search_paths = [repo_path]
        if consensus_root:
            search_paths.insert(0, repo_path / consensus_root)
        
        for search_path in search_paths:
            for pattern in key_patterns:
                for file_path in search_path.rglob(pattern):
                    rel_path = file_path.relative_to(repo_path)
                    
                    # Skip test files
                    if '_test' in str(rel_path):
                        continue
                    if any(x in str(rel_path).lower().split(os.sep) for x in ['test', 'tests']):
                        continue
                    
                    summary = self._get_file_summary(file_path)
                    key_files.append({
                        'path': str(rel_path),
                        'summary': summary
                    })
        
        # Remove duplicates
        seen: Set[str] = set()
        unique_files: List[Dict] = []
        for f in key_files:
            if f['path'] not in seen:
                seen.add(f['path'])
                unique_files.append(f)
        
        return unique_files[:30]
    
    def _find_interfaces(
        self, 
        repo_path: Path, 
        consensus_root: Optional[Path]
    ) -> List[Dict]:
        """Find consensus interface definitions."""
        interfaces: List[Dict] = []
        
        search_path = repo_path / consensus_root if consensus_root else repo_path
        
        for go_file in search_path.rglob('*.go'):
            try:
                content = go_file.read_text(errors='ignore')
                
                # Find Go interface definitions
                pattern = r'type\s+(\w+)\s+interface\s*\{'
                matches = re.findall(pattern, content)
                
                for match in matches:
                    if any(kw in match.lower() for kw in ['consensus', 'engine', 'validator', 'block']):
                        rel_path = go_file.relative_to(repo_path)
                        interfaces.append({
                            'name': match,
                            'file': str(rel_path),
                            'type': 'Go interface'
                        })
            except Exception:
                pass
        
        return interfaces[:20]
    
    def _find_entry_points(self, repo_path: Path) -> List[Dict]:
        """Find consensus module entry points."""
        entry_points: List[Dict] = []
        
        for go_file in repo_path.rglob('*.go'):
            if '_test' in str(go_file):
                continue
            
            try:
                content = go_file.read_text(errors='ignore')
                
                # Find constructor functions
                pattern = r'func\s+(New\w*(?:Consensus|Engine|Validator))\s*\('
                matches = re.findall(pattern, content)
                
                for match in matches:
                    rel_path = go_file.relative_to(repo_path)
                    entry_points.append({
                        'function': match,
                        'file': str(rel_path),
                        'description': 'Consensus component constructor'
                    })
            except Exception:
                pass
        
        return entry_points[:15]
    
    def _find_config_files(self, repo_path: Path) -> List[Dict]:
        """Find configuration files related to consensus."""
        config_files: List[Dict] = []
        
        patterns = ['*.toml', '*.yaml', '*.yml', '*.json']
        
        for pattern in patterns:
            for file_path in repo_path.rglob(pattern):
                rel_path = file_path.relative_to(repo_path)
                
                # Skip excluded directories
                if any(ex in str(rel_path) for ex in self.exclude_dirs):
                    continue
                
                if file_path.is_file():
                    try:
                        content = file_path.read_text(errors='ignore')[:2000]
                        if any(kw in content.lower() for kw in self.consensus_keywords):
                            config_files.append({
                                'path': str(rel_path),
                                'type': file_path.suffix
                            })
                    except Exception:
                        pass
        
        return config_files[:10]
    
    def _find_log_locations(
        self, 
        repo_path: Path, 
        consensus_root: Optional[Path]
    ) -> List[Dict]:
        """Find files with logging calls."""
        log_locations: List[Dict] = []
        
        search_path = repo_path / consensus_root if consensus_root else repo_path
        
        for go_file in search_path.rglob('*.go'):
            try:
                content = go_file.read_text(errors='ignore')
                
                log_patterns = [
                    r'log\.(Info|Debug|Warn|Error|Trace)',
                    r'logger\.(Info|Debug|Warn|Error)',
                    r'slog\.(Info|Debug|Warn|Error)',
                ]
                
                for pattern in log_patterns:
                    if re.search(pattern, content):
                        rel_path = go_file.relative_to(repo_path)
                        log_locations.append({
                            'file': str(rel_path),
                            'description': 'Contains logging calls'
                        })
                        break
            except Exception:
                pass
        
        return log_locations[:20]
    
    def _get_file_summary(self, file_path: Path) -> str:
        """Get a brief summary of a file from its header comments."""
        try:
            with open(file_path, 'r', errors='ignore') as f:
                lines: List[str] = []
                for i, line in enumerate(f):
                    if i > 20:
                        break
                    stripped = line.strip()
                    if stripped.startswith('//') or stripped.startswith('/*') or stripped.startswith('package'):
                        lines.append(stripped)
                
                return ' '.join(lines[:3])[:200]
        except Exception:
            return ''


def find_consensus(repo_path: str, config: Dict) -> Dict:
    """
    Find consensus module in a repository.
    
    Args:
        repo_path: Path to repository
        config: Configuration dictionary
        
    Returns:
        Consensus module analysis results
    """
    finder = ConsensusFinder(config)
    return finder.find_consensus_module(repo_path)
