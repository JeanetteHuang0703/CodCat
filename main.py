#!/usr/bin/env python3
"""
CodCat - Blockchain Consensus Code Analyzer
============================================

A tool for analyzing blockchain consensus module code structure.

Features:
- Directory structure analysis (consensus-only)
- Code depth analysis (consensus-only)
- LOC statistics (consensus-only)
- LLM-assisted modification suggestions

Usage:
    python main.py --repo /path/to/repo --consensus-dir consensus
    python main.py --clone https://github.com/ethereum/go-ethereum --consensus-dir consensus
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

# Rich for beautiful output
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.markdown import Markdown
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

# Git for cloning repositories
try:
    import git
    GIT_AVAILABLE = True
except ImportError:
    GIT_AVAILABLE = False

# Import analyzer modules
from analyzer import (
    get_directory_stats,
    get_depth_stats,
    get_loc_stats,
    find_consensus
)
from llm import LLMClient


def load_config(config_path: str = "config.json") -> Dict:
    """
    Load configuration from JSON file.
    
    Args:
        config_path: Path to config file
        
    Returns:
        Configuration dictionary
    """
    config_file = Path(__file__).parent / config_path
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    # Try example config
    example_config = Path(__file__).parent / "config.example.json"
    if example_config.exists():
        with open(example_config, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    return {}


def clone_repo(url: str, target_dir: str = "./repos") -> str:
    """
    Clone a Git repository.
    
    Args:
        url: Repository URL
        target_dir: Directory to clone into
        
    Returns:
        Path to cloned repository
    """
    if not GIT_AVAILABLE:
        raise RuntimeError("GitPython is required: pip install gitpython")
    
    target_path = Path(target_dir)
    target_path.mkdir(parents=True, exist_ok=True)
    
    repo_name = url.split('/')[-1].replace('.git', '')
    repo_path = target_path / repo_name
    
    if repo_path.exists():
        print(f"Repository already exists: {repo_path}")
        return str(repo_path)
    
    print(f"Cloning {url}...")
    git.Repo.clone_from(url, repo_path, depth=1)  # Shallow clone
    print(f"Clone complete: {repo_path}")
    
    return str(repo_path)


def analyze_repo(
    repo_path: str, 
    config: Dict, 
    use_llm: bool = True, 
    consensus_dir: Optional[str] = None
) -> Dict:
    """
    Analyze a blockchain repository (consensus code only).
    
    Args:
        repo_path: Path to repository
        config: Configuration dictionary
        use_llm: Whether to use LLM analysis
        consensus_dir: User-specified consensus directory (e.g., 'beacon-chain')
    
    Returns:
        Complete analysis results
    """
    repo_path = str(Path(repo_path).resolve())
    
    if not Path(repo_path).exists():
        raise FileNotFoundError(f"Repository not found: {repo_path}")
    
    # Determine consensus directory path
    if consensus_dir:
        consensus_path = Path(repo_path) / consensus_dir
        if not consensus_path.exists():
            raise FileNotFoundError(f"Consensus directory not found: {consensus_path}")
        analysis_path = str(consensus_path)
        consensus_root = consensus_dir
        print(f"\n{'='*60}")
        print(f"Analyzing Repository: {repo_path}")
        print(f"📌 Consensus Directory: {consensus_dir}")
        print(f"{'='*60}\n")
    else:
        # Auto-detect consensus directory
        consensus_info = find_consensus(repo_path, config)
        consensus_root = consensus_info.get('consensus_root')
        
        if consensus_root:
            analysis_path = str(Path(repo_path) / consensus_root)
            print(f"\n{'='*60}")
            print(f"Analyzing Repository: {repo_path}")
            print(f"🔍 Auto-detected Consensus Directory: {consensus_root}")
            print(f"{'='*60}\n")
        else:
            analysis_path = repo_path
            print(f"\n{'='*60}")
            print(f"Analyzing Repository: {repo_path}")
            print(f"⚠️  No consensus directory found, analyzing entire repo")
            print(f"💡 Tip: Use --consensus-dir to specify the consensus directory")
            print(f"{'='*60}\n")
    
    results = {
        'repo_path': repo_path,
        'consensus_root': consensus_root or consensus_dir,
        'analysis_path': analysis_path,
        'analysis_time': datetime.now().isoformat(),
    }
    
    # 1. Directory analysis (consensus only)
    print("📁 Analyzing consensus directory structure...")
    dir_stats = get_directory_stats(analysis_path, config)
    results['directory_analysis'] = dir_stats
    print(f"   Consensus directories: {dir_stats['total_directories']}")
    
    # 2. Depth analysis (consensus only)
    print("\n📊 Analyzing code depth...")
    depth_stats = get_depth_stats(analysis_path, config)
    results['depth_analysis'] = depth_stats
    print(f"   Max directory depth: {depth_stats['max_directory_depth']}")
    print(f"   Max nesting depth: {depth_stats['max_nesting_depth']}")
    print(f"   Avg nesting depth: {depth_stats['avg_nesting_depth']}")
    
    # 3. LOC statistics (consensus only)
    print("\n📈 Counting lines of code...")
    loc_stats = get_loc_stats(analysis_path, config)
    results['loc_analysis'] = loc_stats
    print(f"   Consensus LOC: {loc_stats['total_loc']:,}")
    print(f"   File count: {loc_stats['file_count']}")
    print(f"   Primary language: {loc_stats['primary_language']}")
    
    # 4. Consensus module analysis
    print("\n🔍 Analyzing consensus module structure...")
    if not consensus_dir:
        consensus_info = find_consensus(repo_path, config)
    else:
        consensus_info = find_consensus(analysis_path, config)
        consensus_info['consensus_root'] = consensus_dir
    results['consensus_analysis'] = consensus_info
    print(f"   Project type: {consensus_info['project_type']}")
    print(f"   Consensus algorithm: {consensus_info['consensus_algorithm']}")
    
    # 5. LLM analysis
    if use_llm:
        print("\n🤖 Running LLM analysis...")
        try:
            llm_client = LLMClient(str(Path(__file__).parent / "config.json"))
            
            llm_response = llm_client.analyze_consensus_modification(
                repo_structure=dir_stats['directory_tree'][:5000],
                consensus_files=[f['path'] for f in loc_stats.get('all_files', [])[:50]],
                analysis_results={
                    'consensus_directories': dir_stats['total_directories'],
                    'max_depth': depth_stats['max_directory_depth'],
                    'consensus_loc': loc_stats['total_loc'],
                    'primary_language': loc_stats['primary_language'],
                    'consensus_algorithm': consensus_info['consensus_algorithm'],
                    'consensus_root': consensus_root or consensus_dir
                }
            )
            results['llm_analysis'] = llm_response
            print("   LLM analysis complete!")
        except Exception as e:
            results['llm_analysis'] = f"LLM analysis failed: {str(e)}"
            print(f"   LLM analysis failed: {e}")
    
    return results


def print_report(results: Dict) -> None:
    """Print analysis report to console."""
    
    if RICH_AVAILABLE:
        console = Console()
        
        # Title
        console.print(Panel.fit(
            "[bold blue]Blockchain Consensus Code Analysis Report[/bold blue]\n"
            "[dim](Consensus code only)[/dim]",
            border_style="blue"
        ))
        
        # Results table
        table = Table(title="📊 Analysis Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        dir_analysis = results.get('directory_analysis', {})
        depth_analysis = results.get('depth_analysis', {})
        loc_analysis = results.get('loc_analysis', {})
        consensus_analysis = results.get('consensus_analysis', {})
        
        table.add_row("Consensus Root", results.get('consensus_root', 'N/A'))
        table.add_row("#Directories", str(dir_analysis.get('total_directories', 'N/A')))
        table.add_row("Max Directory Depth", str(depth_analysis.get('max_directory_depth', 'N/A')))
        table.add_row("Max Nesting Depth", str(depth_analysis.get('max_nesting_depth', 'N/A')))
        table.add_row("Consensus LOC", f"{loc_analysis.get('total_loc', 0):,}")
        table.add_row("File Count", str(loc_analysis.get('file_count', 'N/A')))
        table.add_row("Primary Language", loc_analysis.get('primary_language', 'N/A'))
        table.add_row("Project Type", consensus_analysis.get('project_type', 'N/A'))
        table.add_row("Consensus Algorithm", consensus_analysis.get('consensus_algorithm', 'N/A'))
        
        console.print(table)
        
        # LOC by language
        if loc_analysis.get('loc_by_language'):
            console.print("\n[bold]📊 LOC by Language:[/bold]")
            for lang, loc in sorted(
                loc_analysis['loc_by_language'].items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5]:
                console.print(f"  • {lang}: {loc:,}")
        
        # Key files
        if consensus_analysis.get('key_files'):
            console.print("\n[bold]🔑 Key Consensus Files:[/bold]")
            for f in consensus_analysis['key_files'][:10]:
                console.print(f"  • {f['path']}")
        
        # LLM analysis
        if results.get('llm_analysis') and not results['llm_analysis'].startswith('LLM'):
            console.print("\n")
            console.print(Panel(
                Markdown(results['llm_analysis']),
                title="🤖 LLM Analysis: Consensus Modification Guide",
                border_style="green"
            ))
    else:
        # Plain text output
        print("\n" + "="*60)
        print("Blockchain Consensus Code Analysis Report")
        print("(Consensus code only)")
        print("="*60)
        
        print(f"\nConsensus Root: {results.get('consensus_root', 'N/A')}")
        print(f"#Directories: {results.get('directory_analysis', {}).get('total_directories', 'N/A')}")
        print(f"Max Directory Depth: {results.get('depth_analysis', {}).get('max_directory_depth', 'N/A')}")
        print(f"Max Nesting Depth: {results.get('depth_analysis', {}).get('max_nesting_depth', 'N/A')}")
        print(f"Consensus LOC: {results.get('loc_analysis', {}).get('total_loc', 0):,}")
        print(f"File Count: {results.get('loc_analysis', {}).get('file_count', 'N/A')}")
        
        if results.get('llm_analysis'):
            print("\n" + "="*60)
            print("LLM Analysis")
            print("="*60)
            print(results['llm_analysis'])


def save_results(results: Dict, output_dir: str = "./reports") -> None:
    """Save analysis results to files."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    repo_name = Path(results['repo_path']).name
    
    # Save JSON
    json_file = output_path / f"analysis_{repo_name}_{timestamp}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n📄 Results saved: {json_file}")
    
    # Save Markdown report
    md_file = output_path / f"report_{repo_name}_{timestamp}.md"
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write("# Blockchain Consensus Code Analysis Report\n\n")
        f.write(f"**Repository**: {results['repo_path']}\n\n")
        f.write(f"**Consensus Directory**: {results.get('consensus_root', 'N/A')}\n\n")
        f.write(f"**Analysis Time**: {results['analysis_time']}\n\n")
        
        f.write("## Analysis Results\n\n")
        f.write("| Metric | Value |\n")
        f.write("|--------|-------|\n")
        f.write(f"| #Directories | {results.get('directory_analysis', {}).get('total_directories', 'N/A')} |\n")
        f.write(f"| Max Directory Depth | {results.get('depth_analysis', {}).get('max_directory_depth', 'N/A')} |\n")
        f.write(f"| Max Nesting Depth | {results.get('depth_analysis', {}).get('max_nesting_depth', 'N/A')} |\n")
        f.write(f"| Consensus LOC | {results.get('loc_analysis', {}).get('total_loc', 0):,} |\n")
        f.write(f"| File Count | {results.get('loc_analysis', {}).get('file_count', 'N/A')} |\n")
        f.write(f"| Primary Language | {results.get('loc_analysis', {}).get('primary_language', 'N/A')} |\n")
        f.write(f"| Project Type | {results.get('consensus_analysis', {}).get('project_type', 'N/A')} |\n")
        f.write(f"| Consensus Algorithm | {results.get('consensus_analysis', {}).get('consensus_algorithm', 'N/A')} |\n")
        
        # LOC by language
        loc_by_lang = results.get('loc_analysis', {}).get('loc_by_language', {})
        if loc_by_lang:
            f.write("\n## LOC by Language\n\n")
            f.write("| Language | LOC |\n")
            f.write("|----------|-----|\n")
            for lang, loc in sorted(loc_by_lang.items(), key=lambda x: x[1], reverse=True):
                f.write(f"| {lang} | {loc:,} |\n")
        
        if results.get('llm_analysis') and not results['llm_analysis'].startswith('LLM'):
            f.write("\n## LLM Analysis: Consensus Modification Guide\n\n")
            f.write(results['llm_analysis'])
    
    print(f"📄 Report saved: {md_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="CodCat - Blockchain Consensus Code Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Auto-detect consensus directory
  python main.py --repo /path/to/go-ethereum
  
  # Specify consensus directory (recommended)
  python main.py --repo /path/to/prysm --consensus-dir beacon-chain
  python main.py --repo /path/to/go-ethereum --consensus-dir consensus
  
  # Clone and analyze
  python main.py --clone https://github.com/ethereum/go-ethereum --consensus-dir consensus
  python main.py --clone https://github.com/OffchainLabs/prysm --consensus-dir beacon-chain
        """
    )
    
    parser.add_argument('--repo', '-r', type=str, help='Path to local repository')
    parser.add_argument('--clone', '-c', type=str, help='Clone repository from URL')
    parser.add_argument('--consensus-dir', '-d', type=str, 
                        help='Consensus directory (e.g., beacon-chain, consensus)')
    parser.add_argument('--no-llm', action='store_true', help='Skip LLM analysis')
    parser.add_argument('--output', '-o', type=str, default='./reports', help='Output directory')
    parser.add_argument('--config', type=str, default='config.json', help='Config file path')
    
    args = parser.parse_args()
    
    # Determine repository path
    if args.clone:
        repo_path = clone_repo(args.clone)
    elif args.repo:
        repo_path = args.repo
    else:
        parser.print_help()
        print("\n❌ Please specify --repo or --clone")
        sys.exit(1)
    
    # Load configuration
    config = load_config(args.config)
    
    # Run analysis
    results = analyze_repo(
        repo_path, 
        config, 
        use_llm=not args.no_llm,
        consensus_dir=args.consensus_dir
    )
    
    # Print report
    print_report(results)
    
    # Save results
    save_results(results, args.output)


if __name__ == "__main__":
    main()
