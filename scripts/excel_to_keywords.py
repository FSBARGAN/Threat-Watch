"""Convert the first column of an Excel sheet into a keywords JSON list.

Usage:
    python scripts/excel_to_keywords.py companies.xlsx config/keywords.json
"""

import json
import sys

import pandas as pd


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, target = sys.argv[1], sys.argv[2]
    names = pd.read_excel(source).iloc[:, 0].dropna().astype(str).str.strip().tolist()
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(names, fh, ensure_ascii=False, indent=4)
    print(f"Saved {len(names)} keywords to {target}")


if __name__ == "__main__":
    main()
