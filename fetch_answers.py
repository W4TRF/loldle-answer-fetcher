#!/usr/bin/env python3

import base64
import json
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

    key_material = b""
    previous = b""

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

    return json.loads(
        decrypt_aes_base64(
            response.text.strip(),
            OUTER_KEY
        )
    )


def get_mode_data(cache: dict, mode: str, region: str) -> dict | None:
    key = f"{mode}_answerEncrypted_{region}"

    if key not in cache:
        return None

    try:
        return json.loads(
            decrypt_aes_base64(
                cache[key],
                INNER_KEY
            )
        )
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
        "quote": data.get("question")
    }


def parse_ability(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero"),
        "key": data.get("ability_letter")
    }


def parse_emoji(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero"),
        "emojis": data.get("emojis")
    }


def parse_splash(data):
    return {
        "champion": data.get("champion_name"),
        "game": data.get("game_numero"),
        "skin": data.get("splash_name")
    }


def main():
    cache = fetch_cache_data()

    classic = get_mode_data(cache, "classic", "europe")

    if not classic:
        print("No data found")
        return

    print(parse_classic(classic))


if __name__ == "__main__":
    main()