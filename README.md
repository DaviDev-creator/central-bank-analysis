# Central Bank Monetary Analysis

Python CLI tool that extracts, compares and projects monetary policy data from the world's leading central banks.

## Features

- **10 Central Banks**: Fed, ECB, BoE, BoJ, SNB, BoC, RBA, RBNZ, Norges Bank, Riksbank
- **Auto-extraction**: Scrapes official portals for current rates and decisions
- **Stance Classification**: Hawkish / Dovish / Neutral
- **Projection**: Generates Q-quarter narrative with divergence analysis

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python central_bank_analysis.py
```

Output:
- Markdown comparison table
- Q-quarter projection narrative
- JSON report saved locally

## Requirements

- Python 3.10+
- requests
- beautifulsoup4

## Central Banks Covered

| Bank | Country |
|------|---------|
| Federal Reserve | USA |
| European Central Bank | Euro Area |
| Bank of England | UK |
| Bank of Japan | Japan |
| Swiss National Bank | Switzerland |
| Bank of Canada | Canada |
| Reserve Bank of Australia | Australia |
| Reserve Bank of New Zealand | New Zealand |
| Norges Bank | Norway |
| Sveriges Riksbank | Sweden |
