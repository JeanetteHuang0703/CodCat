# CodCat 🐱 - Blockchain Consensus Code Analyzer

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT">
  <img src="https://img.shields.io/badge/blockchain-consensus-orange.svg" alt="Blockchain Consensus">
</p>

A powerful tool for analyzing blockchain consensus module code. It focuses **exclusively on consensus-related code** and provides:

- 📁 **Directory Analysis** - Count subdirectories in consensus modules
- 📊 **Code Depth Analysis** - Measure directory depth and code nesting complexity
- 📈 **LOC Statistics** - Lines of code counting for consensus code only
- 🤖 **LLM-Powered Analysis** - AI-assisted suggestions for consensus modification/replacement

## 🌟 Features

- **Consensus-Focused**: Only analyzes code within the specified consensus directory
- **Multi-Language Support**: Go, Rust, Python, JavaScript, TypeScript, Solidity, Java
- **Auto-Detection**: Automatically identifies consensus directories and algorithms
- **LLM Integration**: Supports OpenAI, Azure OpenAI, and compatible APIs (DeepSeek, Moonshot, etc.)
- **Rich Reports**: Generates both JSON and Markdown reports

## 📦 Installation

```bash
git clone https://github.com/yourusername/CodCat.git
cd CodCat

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## ⚙️ Configuration

Copy the example config and add your LLM API key:

```bash
cp config.example.json config.json
```

Edit `config.json`:

```json
{
    "llm": {
        "api_key": "YOUR_API_KEY_HERE",
        "model": "gpt-4",
        "base_url": "https://api.openai.com/v1"
    }
}
```

**Supported LLM Providers:**
- OpenAI (GPT-4, GPT-3.5)
- Azure OpenAI
- Moonshot (Kimi)
- DeepSeek
- Any OpenAI-compatible API

## 🚀 Quick Start

### Basic Usage

```bash
# Analyze with auto-detected consensus directory
python main.py --repo /path/to/blockchain-project

# ⭐ Recommended: Specify consensus directory explicitly
python main.py --repo /path/to/prysm --consensus-dir beacon-chain
python main.py --repo /path/to/go-ethereum --consensus-dir consensus

# Clone and analyze from GitHub
python main.py --clone https://github.com/ethereum/go-ethereum --consensus-dir consensus

# Without LLM analysis (faster)
python main.py --repo /path/to/project --consensus-dir consensus --no-llm
```

### Command Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--repo` | `-r` | Path to local repository |
| `--clone` | `-c` | Clone from remote URL |
| `--consensus-dir` | `-d` | Specify consensus directory (e.g., `beacon-chain`, `consensus`) |
| `--no-llm` | | Skip LLM analysis |
| `--output` | `-o` | Output directory (default: `./reports`) |
| `--config` | | Config file path (default: `config.json`) |

## 📊 Example Output

```
============================================================
Analyzing Repository: /home/user/repos/prysm
📌 Consensus Directory: beacon-chain
============================================================

📁 Analyzing consensus directory structure...
   Consensus directories: 124

📊 Analyzing code depth...
   Max directory depth: 5
   Max nesting depth: 13
   Avg nesting depth: 4.63

📈 Counting lines of code...
   Consensus LOC: 257,838
   File count: 1,222
   Primary language: Go

┌─────────────────────────────┬───────────────────────────────────┐
│ Metric                      │ Value                             │
├─────────────────────────────┼───────────────────────────────────┤
│ Consensus Root              │ beacon-chain                      │
│ #Directories                │ 124                               │
│ Max Directory Depth         │ 5                                 │
│ Max Nesting Depth           │ 13                                │
│ Consensus LOC               │ 257,838                           │
│ File Count                  │ 1,222                             │
│ Primary Language            │ Go                                │
└─────────────────────────────┴───────────────────────────────────┘
```

## 🔧 Supported Projects

| Project | Consensus Directory | Example Command |
|---------|---------------------|-----------------|
| go-ethereum | `consensus` | `--consensus-dir consensus` |
| prysm | `beacon-chain` | `--consensus-dir beacon-chain` |
| tendermint | `consensus` | `--consensus-dir consensus` |
| aptos-core | `consensus` | `--consensus-dir consensus` |
| fabric | `orderer/consensus` | `--consensus-dir orderer/consensus` |
| cosmos-sdk | `x/staking` | `--consensus-dir x/staking` |

## 📁 Project Structure

```
CodCat/
├── main.py                 # Main entry point
├── config.json             # Configuration (create from example)
├── config.example.json     # Example configuration
├── requirements.txt        # Python dependencies
├── analyzer/               # Code analysis modules
│   ├── __init__.py
│   ├── directory_analyzer.py   # Directory structure analysis
│   ├── depth_analyzer.py       # Code depth analysis
│   ├── loc_counter.py          # Lines of code counter
│   └── consensus_finder.py     # Consensus module detection
├── llm/                    # LLM integration
│   ├── __init__.py
│   ├── llm_api.py              # LLM API client
│   └── prompts.py              # Prompt templates
└── reports/                # Generated reports (gitignored)
```

## 🤖 LLM Analysis

When LLM analysis is enabled, CodCat provides:

1. **Consensus Architecture Analysis** - Identifies consensus algorithms and core components
2. **Replacement Guide** - Step-by-step guide for replacing consensus algorithms
3. **Modification Guide** - How to adjust consensus parameters and logic
4. **Logging Guide** - Where and how to add/modify logging

## 📝 Output Files

Reports are saved in the `reports/` directory:

- `analysis_<repo>_<timestamp>.json` - Full analysis data in JSON format
- `report_<repo>_<timestamp>.md` - Human-readable Markdown report

## 🛠️ Development

```bash
# Install development dependencies
pip install -r requirements.txt

# Run with verbose output
python main.py --repo /path/to/repo --consensus-dir consensus --no-llm
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## ⭐ Star History

If you find this project useful, please consider giving it a star!

## 📧 Contact

For questions or suggestions, please open an issue on GitHub.
