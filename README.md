<h1 align="center">🛰️ Threat Watch</h1>

<p align="center">
  Automated threat-intelligence monitoring for public Telegram channels where threat actors and researchers post about attacks, leaks and breaches.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Telegram-Telethon-26A5E4?style=flat-square&logo=telegram&logoColor=white" alt="Telethon">
  <img src="https://img.shields.io/badge/NLP-spaCy-09A3D5?style=flat-square&logo=spacy&logoColor=white" alt="spaCy">
  <img src="https://img.shields.io/badge/GitHub_Actions-Hourly-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions">
  <img src="https://img.shields.io/badge/Power_BI-Dashboard-F2C811?style=flat-square&logo=powerbi&logoColor=black" alt="Power BI">
</p>

---

## ✨ The problem it solves

Analysts used to check dozens of Telegram channels by hand to see whether an organization they track had been mentioned. **Threat Watch** collects new posts every hour, tags each one, and saves the results as structured JSON that feeds a **Power BI dashboard**, so the team reviews one view instead of many sources.

## 🔄 How it works

```mermaid
flowchart LR
    A[📡 Public Telegram channels] --> B[Collector<br/>Telethon]
    B --> C[Classifier]
    C --> C1[Attack type<br/>rule-based]
    C --> C2[Tracked organizations<br/>keyword match]
    C --> C3[Countries & cities<br/>spaCy NER]
    C1 & C2 & C3 --> D[(posts.json)]
    D --> E[📊 Power BI dashboard]
```

For every new post, Threat Watch records:

| Field | How it is produced |
|---|---|
| `Attack Type` | Rule-based classification: DDoS, Hacking, Defacement, Data Breach, Phishing or Unknown |
| `Matched Keywords` | Whole-word, case-insensitive match against your list of tracked organizations |
| `Location` | Countries and cities detected with spaCy named-entity recognition |
| `URLs` | Links included in the post |
| `discovered` | Post date |

Results are grouped by channel in `data/posts.json`. Channels that can't be opened are logged to `data/failed_channels.json` so the list can be maintained.

## 🚀 Getting started

**Requirements:** Python 3.11+ and a Telegram API ID and hash from [my.telegram.org](https://my.telegram.org).

```bash
# 1. Install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 2. Add credentials
cp .env.example .env                 # add TELEGRAM_API_ID and TELEGRAM_API_HASH
python scripts/create_session.py     # log in once, copy the printed value into TELEGRAM_SESSION

# 3. Add the organizations you track, then run
cp config/keywords.example.json config/keywords.json
python -m threat_watch
```

To build the keyword list from a spreadsheet:

```bash
python scripts/excel_to_keywords.py organizations.xlsx config/keywords.json
```

## ⚙️ Configuration

All credentials come from environment variables. Nothing secret is stored in the code.

| Variable | Required | Description |
|---|---|---|
| `TELEGRAM_API_ID` | ✅ | Telegram API ID |
| `TELEGRAM_API_HASH` | ✅ | Telegram API hash |
| `TELEGRAM_SESSION` | ✅ | Session string from `scripts/create_session.py` |
| `KEYWORDS_JSON` | | Tracked organizations as a JSON list; overrides `KEYWORDS_FILE` |
| `KEYWORDS_FILE` | | Keywords list path (default `config/keywords.json`) |
| `CHANNELS_FILE` | | Channel list path (default `config/channels.json`) |
| `OUTPUT_FILE` | | Output path (default `data/posts.json`) |
| `MESSAGE_LIMIT` | | Recent posts to check per channel (default `100`) |

## ⏰ Scheduled runs with GitHub Actions

`.github/workflows/collect.yml` runs every hour. Add these secrets under **Settings → Secrets and variables → Actions**:

- `TELEGRAM_API_ID`
- `TELEGRAM_API_HASH`
- `TELEGRAM_SESSION`
- `KEYWORDS_JSON` (e.g. `["Example Corp", "Contoso"]`)

Each run executes the tests, collects new posts and uploads `data/` as a private workflow artifact. Collected data is never committed, so it stays out of the public repository.

## 🗂️ Project structure

```
threat_watch/
  config.py              # Settings from environment variables
  classify.py            # Attack type, keyword and location tagging
  collector.py           # Telegram collection and JSON output
scripts/
  create_session.py      # One-time Telegram login, prints a session string
  excel_to_keywords.py   # Excel list of organizations → keywords JSON
config/
  channels.json          # Monitored channels
  keywords.example.json  # Template for your private tracking list
tests/
  test_classify.py
.github/workflows/
  collect.yml            # Hourly run on GitHub Actions
```

## 🧪 Running tests

```bash
pip install pytest
pytest -q
```

## ⚠️ Responsible use

Threat Watch only reads **public** channels. Keep your tracking list, session string and collected data private, and follow your organization's policies when monitoring threat-actor content.
