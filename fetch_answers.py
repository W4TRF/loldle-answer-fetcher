#!/usr/bin/env python3

import json
import time
import requests

CACHE_URL = "https://cache.loldle.net/cache.json"

def fetch_cache_data():
    url = f"{CACHE_URL}?_={int(time.time() * 1000)}"
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.text

def main():
    print(fetch_cache_data())

if __name__ == "__main__":
    main()