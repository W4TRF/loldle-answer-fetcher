# loldle-answer-fetcher

Fetches and decrypts the daily answers from [LoLdle](https://loldle.net) for the America and Europe regions.

LoLdle serves its answers as AES-encrypted payloads via a CDN cache endpoint. This tool replicates
the client-side decryption logic to retrieve the plaintext results directly, without going through
the website. Supports all five game modes: Classic, Quote, Ability, Emoji, and Splash.

## Requirements

- Python 3.10+
- requests >= 2.31.0
- pycryptodome >= 3.19.0

## Installation

```bash
git clone https://github.com/W4TRF/loldle-answer-fetcher.git
cd loldle-answer-fetcher
pip install -r requirements.txt
```

## Usage

```bash
# Get today's answers
python fetch_answers.py

# Get answers for a single region
python fetch_answers.py --region europe
python fetch_answers.py --region america

# Get answers with JSON output
python fetch_answers.py --json

# Save to a JSON file
python fetch_answers.py --json --output today.json
```

## Example Output

```
EUROPE
classic: Ahri (1532)
quote: Yasuo (1532)
ability: Lux (1532)
emoji: Jinx (1532)
splash: Ezreal (1532)

AMERICA
classic: Ahri (1532)
quote: Yasuo (1532)
ability: Lux (1532)
emoji: Jinx (1532)
splash: Ezreal (1532)
```

## Notes

The decryption keys are embedded in the LoLdle client-side JavaScript. If the tool stops
returning valid data, the keys at the top of `fetch_answers.py` likely need to be updated.

## Disclaimer

This project is not affiliated with Riot Games or LoLdle.
League of Legends and all associated assets are trademarks of Riot Games.

## License

[MIT](LICENSE) - Copyright (c) 2026 W4TRF
