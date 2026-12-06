# Threat Watch

Automated threat-intelligence monitoring for public Telegram channels where threat actors and
researchers post about attacks, leaks, and breaches.

Analysts used to check dozens of channels by hand to see whether an organization they track had
been mentioned. Threat Watch collects new posts every hour, tags each one, and saves the results as
structured JSON that feeds a Power BI dashboard, so the team reviews one view instead of many
sources.

## What it does

For every new post in the monitored channels, Threat Watch records:

| Field | How it is produced |
| --- | --- |
| `Attack Type` | Rule-based classification: DDoS, Hacking, Defacement, Data Breach, Phishing, or Unknown |
| `Matched Keywords` | Whole-word, case-insensitive match against your list of tracked organizations |
| `Location` | Countries and cities detected with spaCy named-entity recognition |
| `URLs` | Links included in the post |
| `discovered` | Post date |

Output is grouped by channel in `data/posts.json`. Channels that cannot be opened are logged to
`data/failed_channels.json` so the list can be maintained.

## Project structure

```
threat_watch/
  config.py      # settings from environment variables
  classify.py    # attack type, keyword, and location tagging
  collector.py   # Telegram collection and JSON output
scripts/
  create_session.py     # one-time Telegram login, prints a session string
  excel_to_keywords.py  # turn an Excel list of organizations into keywords JSON
config/
  channels.json            # monitored channels
  keywords.example.json    # template for your private tracking list
tests/
  test_classify.py
.github/workflows/collect.yml  # hourly run on GitHub Actions
```

## Getting started

Requires Python 3.11 or later and a Telegram API ID and hash from
[my.telegram.org](https://my.telegram.org).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

cp .env.example .env        # then add TELEGRAM_API_ID and TELEGRAM_API_HASH
python scripts/create_session.py   # log in once, copy the printed value into TELEGRAM_SESSION

cp config/keywords.example.json config/keywords.json   # add the organizations you track
python -m threat_watch
```

To build the keyword list from a spreadsheet:

```bash
python scripts/excel_to_keywords.py organizations.xlsx config/keywords.json
```

## Configuration

All credentials come from environment variables. Nothing secret is stored in the code.

| Variable | Required | Description |
| --- | --- | --- |
| `TELEGRAM_API_ID` | Yes | Telegram API ID |
| `TELEGRAM_API_HASH` | Yes | Telegram API hash |
| `TELEGRAM_SESSION` | Yes | Session string from `scripts/create_session.py` |
| `KEYWORDS_JSON` | No | Tracked organizations as a JSON list; overrides `KEYWORDS_FILE` |
| `KEYWORDS_FILE` | No | Path to the keywords list (default `config/keywords.json`) |
| `CHANNELS_FILE` | No | Path to the channel list (default `config/channels.json`) |
| `OUTPUT_FILE` | No | Output path (default `data/posts.json`) |
| `MESSAGE_LIMIT` | No | Recent posts to check per channel (default `100`) |

## Scheduled runs with GitHub Actions

The workflow in `.github/workflows/collect.yml` runs every hour. Add these repository secrets under
**Settings → Secrets and variables → Actions**:

- `TELEGRAM_API_ID`
- `TELEGRAM_API_HASH`
- `TELEGRAM_SESSION`
- `KEYWORDS_JSON` (for example `["Example Corp", "Contoso"]`)

Each run executes the tests, collects new posts, and uploads `data/` as a workflow artifact. Collected
data is never committed, so it stays out of the public repository.

## Running tests

```bash
pip install pytest
pytest -q
```

## Responsible use

Threat Watch only reads public channels. Keep your tracking list, session string, and collected
data private, and follow your organization's policies when monitoring threat-actor content.
