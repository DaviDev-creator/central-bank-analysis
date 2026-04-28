#!/usr/bin/env python3
"""
Central Bank Monetary Analysis Tool
Converte la skill central-bank-monetary-analysis in uno script Python.
Estrae, compara e proietta i tassi di policy dalle principali banche centrali.
"""

import requests
from bs4 import BeautifulSoup
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
import json

# ============================================================
# CONFIGURAZIONE
# ==========================================================

CENTRAL_BANKS = {
    "Federal Reserve (USA)": {
        "url": "https://www.federalreserve.gov",
        "rate_selector": ".rate-info",  # da ajustare in base al sito
        "name": "Fed"
    },
    "European Central Bank": {
        "url": "https://www.ecb.europa.eu",
        "rate_selector": ".ecb-rate",
        "name": "ECB"
    },
    "Bank of England": {
        "url": "https://www.bankofengland.co.uk",
        "rate_selector": ".rate",
        "name": "BoE"
    },
    "Bank of Japan": {
        "url": "https://www.boj.or.jp/en",
        "rate_selector": ".policy-rate",
        "name": "BoJ"
    },
    "Swiss National Bank": {
        "url": "https://www.snb.ch/en",
        "rate_selector": ".snb-rate",
        "name": "SNB"
    },
    "Bank of Canada": {
        "url": "https://www.bankofcanada.ca",
        "rate_selector": ".rate-info",
        "name": "BoC"
    },
    "Reserve Bank of Australia": {
        "url": "https://www.rba.gov.au",
        "rate_selector": ".cash-rate",
        "name": "RBA"
    },
    "Reserve Bank of New Zealand": {
        "url": "https://www.rbnz.govt.nz",
        "rate_selector": ".ocr-rate",
        "name": "RBNZ"
    },
    "Norges Bank (Norway)": {
        "url": "https://www.norges-bank.no/en",
        "rate_selector": ".policy-rate",
        "name": "NB"
    },
    "Riksbank (Sweden)": {
        "url": "https://www.riksbank.se/en-gb",
        "rate_selector": ".repo-rate",
        "name": "RIKS"
    },
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


# ============================================================
# DATA CLASSES
# ============================================================

@dataclass
class CentralBankData:
    name: str
    full_name: str
    current_rate: Optional[str] = None
    recent_decision: Optional[str] = None
    forward_guidance: Optional[str] = None
    stance: Optional[str] = None  # Hawkish, Dovish, Neutral
    last_updated: Optional[str] = None
    error: Optional[str] = None


# ============================================================
# ESTRATTORI
# ============================================================

def extract_federal_reserve(url: str) -> CentralBankData:
    """Estrae dati dalla Federal Reserve."""
    data = CentralBankData(name="Fed", full_name="Federal Reserve (USA)")
    try:
        resp = requests.get(url + "/monetarypolicy/openmarket.htm", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        # Cerca il tasso di policy attuale
        # La Fed tipicamente mostra il Federal Funds Rate
        text = soup.get_text()

        # Pattern comune per estrarre il tasso
        import re
        rate_match = re.search(r'federal funds rate[:\s]+([0-9.]+)%', text, re.IGNORECASE)
        if rate_match:
            data.current_rate = rate_match.group(1) + "%"

        # Cerca la decisione più recente
        decision_match = re.search(r'(cut|raise|hold|unchanged|maintain)', text, re.IGNORECASE)
        if decision_match:
            data.recent_decision = decision_match.group(1).title()

    except Exception as e:
        data.error = str(e)

    return data


def extract_ecb(url: str) -> CentralBankData:
    """Estrae dati dalla BCE."""
    data = CentralBankData(name="ECB", full_name="European Central Bank")
    try:
        resp = requests.get(url + "/en/home", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text()

        import re
        rate_match = re.search(r'(main refinancing operation|deposit facility)[^0-9]*([0-9.]+)%', text, re.IGNORECASE)
        if rate_match:
            data.current_rate = rate_match.group(2) + "%"

    except Exception as e:
        data.error = str(e)

    return data


def extract_bank_of_england(url: str) -> CentralBankData:
    """Estrae dati dalla Bank of England."""
    data = CentralBankData(name="BoE", full_name="Bank of England")
    try:
        resp = requests.get(url + "/boeapps/nbki", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text()

        import re
        rate_match = re.search(r'bank rate[:\s]+([0-9.]+)%', text, re.IGNORECASE)
        if rate_match:
            data.current_rate = rate_match.group(1) + "%"

    except Exception as e:
        data.error = str(e)

    return data


def extract_bank_of_japan(url: str) -> CentralBankData:
    """Estrae dati dalla Bank of Japan."""
    data = CentralBankData(name="BoJ", full_name="Bank of Japan")
    try:
        resp = requests.get(url + "/en/statistics/", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text()

        import re
        rate_match = re.search(r'(policy rate|yield curve control)[^0-9]*([0-9.]+)%', text, re.IGNORECASE)
        if rate_match:
            data.current_rate = rate_match.group(2) + "%"

    except Exception as e:
        data.error = str(e)

    return data


def extract_generic(url: str, name: str, full_name: str) -> CentralBankData:
    """Estrazione generica per banche senza parser dedicato."""
    data = CentralBankData(name=name, full_name=full_name)
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text()

        import re
        rate_patterns = [
            r'policy rate[:\s]+([0-9.]+)%',
            r'interest rate[:\s]+([0-9.]+)%',
            r'cash rate[:\s]+([0-9.]+)%',
            r'ocr[:\s]+([0-9.]+)%',
            r'repo rate[:\s]+([0-9.]+)%',
        ]

        for pattern in rate_patterns:
            rate_match = re.search(pattern, text, re.IGNORECASE)
            if rate_match:
                data.current_rate = rate_match.group(1) + "%"
                break

        if not data.current_rate:
            data.error = "Rate pattern not found"

    except Exception as e:
        data.error = str(e)

    return data


# ============================================================
# MAIN EXTRACTION
# ============================================================

def extract_all_data() -> list[CentralBankData]:
    """Estrae dati da tutte le 10 banche centrali."""
    results = []

    # Parser specifici per le banche principali
    extractors = {
        "Federal Reserve (USA)": extract_federal_reserve,
        "European Central Bank": extract_ecb,
        "Bank of England": extract_bank_of_england,
        "Bank of Japan": extract_bank_of_japan,
    }

    for bank_name, info in CENTRAL_BANKS.items():
        print(f"Estraendo dati da {bank_name}...")

        if bank_name in extractors:
            data = extractors[bank_name](info["url"])
        else:
            data = extract_generic(info["url"], info["name"], bank_name)

        results.append(data)

    return results


# ============================================================
# COMPARAZIONE E STANCE
# ============================================================

def classify_stance(data: CentralBankData) -> CentralBankData:
    """Classifica la stance della banca centrale in base ai dati estratti."""
    if data.error or not data.current_rate:
        return data

    # Logica semplificata di classificazione
    # In una versione completa, analizzeremmo anche forward guidance e statement

    try:
        rate = float(data.current_rate.rstrip('%'))

        # Classificazione basata sul livello del tasso
        if rate >= 4.0:
            data.stance = "Hawkish"  # Tassi alti = restrittivo
        elif rate <= 1.0:
            data.stance = "Dovish"   # Tassi bassi = accomodante
        else:
            data.stance = "Neutral"

    except ValueError:
        pass

    return data


def build_comparison_table(data_list: list[CentralBankData]) -> str:
    """Genera una tabella comparativa markdown."""

    header = "| Banca Centrale | Tasso Attuale | Decisione | Stance |\n"
    header += "| :--- | :--- | :--- | :--- |\n"

    rows = []
    for data in data_list:
        if data.error:
            rate = f"⚠️ {data.error[:20]}"
            stance = "—"
        else:
            rate = data.current_rate or "—"
            stance = data.stance or "—"

        rows.append(f"| {data.full_name} | {rate} | {data.recent_decision or '—'} | {stance} |")

    return header + "\n".join(rows)


# ============================================================
# PROIEZIONI
# ============================================================

def generate_projection(data_list: list[CentralBankData]) -> str:
    """Genera una proiezione basata sui dati estratti."""

    hawkish_count = sum(1 for d in data_list if d.stance == "Hawkish")
    dovish_count = sum(1 for d in data_list if d.stance == "Dovish")
    neutral_count = sum(1 for d in data_list if d.stance == "Neutral")

    total = len(data_list)
    successful = total - sum(1 for d in data_list if d.error)

    # Determina il trend principale
    if hawkish_count > dovish_count + neutral_count:
        primary_narrative = "Synchronized Hawkish Stance"
        description = "Multiple central banks maintaining restrictive policy."
    elif dovish_count > hawkish_count + neutral_count:
        primary_narrative = "Synchronized Easing"
        description = "Broad monetary easing trend across major economies."
    elif hawkish_count == dovish_count:
        primary_narrative = "Fragmented Volatility"
        description = "Divergent monetary policies creating cross-market tensions."
    else:
        primary_narrative = "Vigilant Pause"
        description = "Central banks holding rates while monitoring data."

    # Identifica divergenze
    divergences = []
    for data in data_list:
        if data.stance in ["Hawkish", "Dovish"]:
            divergences.append(f"{data.name} ({data.stance})")

    month = datetime.now().month
    quarter = (month - 1) // 3 + 1

    projection = f"""
# Proiezione Q{quarter} {datetime.now().year}

## Primary Narrative: {primary_narrative}
{description}

## Analisi Dati
- Banche analizzate: {successful}/{total}
- Hawkish: {hawkish_count} | Dovish: {dovish_count} | Neutral: {neutral_count}

## Divergence Analysis
{" | ".join(divergences) if divergences else "Nessuna divergenza significativa rilevata."}

## Risk Factors
1. **Geopolitici**: Tensioni commerciali, conflitti regionali
2. **Economici**: Inflation persistence, slowdown growth
3. **Mercati**: Currency volatility, risk-off episodes

## Raccomandazioni
- Monitorare: Fed, ECB, BoJ per pivot signals
- Focus su: Forward guidance e meeting minutes
- Attenzione a: Unexpected data prints che potrebbero alterare projections
"""

    return projection.strip()


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 60)
    print("CENTRAL BANK MONETARY ANALYSIS")
    print("=" * 60)
    print()

    # 1. Estrazione
    print("STEP 1: Estrazione dati dalle banche centrali...\n")
    data_list = extract_all_data()

    # 2. Classificazione stance
    print("\nSTEP 2: Classificazione stance...\n")
    data_list = [classify_stance(d) for d in data_list]

    # 3. Tabella comparativa
    print("STEP 3: Building comparison table...\n")
    table = build_comparison_table(data_list)
    print(table)

    # 4. Proiezione
    print("\n")
    projection = generate_projection(data_list)
    print(projection)

    # 5. Export JSON
    output_file = f"central_bank_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    export_data = {
        "timestamp": datetime.now().isoformat(),
        "data": [
            {
                "name": d.full_name,
                "current_rate": d.current_rate,
                "recent_decision": d.recent_decision,
                "stance": d.stance,
                "error": d.error
            }
            for d in data_list
        ],
        "projection": projection
    }

    with open(output_file, "w") as f:
        json.dump(export_data, f, indent=2)

    print(f"\n\n✅ Report salvato in: {output_file}")


if __name__ == "__main__":
    main()
