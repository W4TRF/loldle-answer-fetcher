#!/usr/bin/env python3
"""
fetch_answers.py
Fetch LoLdle daily answers (America / Europe).

Usage:
    python fetch_answers.py
    python fetch_answers.py --region america
    python fetch_answers.py --json
    python fetch_answers.py --json --output today.json
"""

import argparse
import base64
import json
import sys
import time
from Crypto.Cipher import AES
from Crypto.Hash import MD5
import requests


CACHE_URL = "https://cache.loldle.net/cache.json"
OUTER_KEY = "D5XCtTOObw"
INNER_KEY = "QhDZJfngdx"

def decrypt_aes_base64(encoded_text: str, password: str) -> str:
    raw_data = base64.b64decode(encoded_text)
    salt = raw_data[8:16]
    ciphertext = raw_data[16:]

    key_material, previous = b"", b""

    while len(key_material) < 48:
        previous = MD5.new(previous + password.encode() + salt).digest()
        key_material += previous

    key = key_material[:32]
    iv = key_material[32:48]

    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted = cipher.decrypt(ciphertext)

    return decrypted[:-decrypted[-1]].decode("utf-8")

def fetch_cache_data() -> dict:
    url = f"{CACHE_URL}?_={int(time.time() * 1000)}"
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    return json.loads(decrypt_aes_base64(response.text.strip(), OUTER_KEY))


def get_mode_data(cache: dict, mode: str, region: str) -> dict | None:
    key = f"{mode}_answerEncrypted_{region}"

    if key not in cache:
        return None

    try:
        return json.loads(decrypt_aes_base64(cache[key], INNER_KEY))
    except Exception:
        return None

def parse_classic(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero")
    }


def parse_quote(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero"),
        "quote": data.get("question"),
        "audio": data.get("audio_url")
    }


def parse_ability(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero"),
        "key": data.get("ability_letter"),
        "image": data.get("ability_img_url")
    }


def parse_emoji(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero"),
        "emojis": data.get("emojis"),
        "title": data.get("title")
    }


def parse_splash(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero"),
        "skin": data.get("splash_name"),
        "image": data.get("splash_img_url")
    }


PARSERS = {
    "classic": parse_classic,
    "quote": parse_quote,
    "ability": parse_ability,
    "emoji": parse_emoji,
    "splash": parse_splash,
}


def build_today_data(regions: list[str]) -> dict:
    cache = fetch_cache_data()
    result = {}

    for region in regions:
        result[region] = {}

        for mode, parser in PARSERS.items():
            raw_data = get_mode_data(cache, mode, region)
            if raw_data:
                result[region][mode] = parser(raw_data)

    return result


def print_text_output(data: dict):
    for region, modes in data.items():
        print(region.upper())

        for mode, values in modes.items():
            champion = values.get("champion")
            game = values.get("game")
            print(f"{mode}: {champion} ({game})")

        print()


def print_json_output(data: dict):
    print(json.dumps(data, ensure_ascii=False, indent=2))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", choices=["america", "europe", "both"], default="both")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--output")

    args = parser.parse_args()

    regions = ["america", "europe"] if args.region == "both" else [args.region]

    try:
        data = build_today_data(regions)
    except requests.RequestException as e:
        print(f"Network error: {e}", file=sys.stderr)
        sys.exit(1)

    json_data = json.dumps(data, ensure_ascii=False, indent=2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(json_data)
        return

    if args.json:
        print_json_output(data)
    else:
        print_text_output(data)


if __name__ == "__main__":
    main()