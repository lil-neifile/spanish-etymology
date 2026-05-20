import os
from pathlib import Path
from typing import Any, Optional

import httpx
import pandas as pd
from dotenv import load_dotenv

from .prompts import EtymologyPrompts
from .schemas import EtymologyDifference


load_dotenv()
DICTIONARY_API_KEY = os.getenv("DICTIONARY_API_KEY")
PROJECT_ROOT = Path(__file__).resolve().parent.parent


async def fetch_word_translation(word: str) -> list[str]:
    if not DICTIONARY_API_KEY:
        return []

    url = f"https://dictionaryapi.com/api/v3/references/spanish/json/{word}?key={DICTIONARY_API_KEY}"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url=url)
            response.raise_for_status()
            data = response.json()

        if isinstance(data, list) and data and isinstance(data[0], dict):
            return data[0].get("shortdef", [])
    except Exception:
        return []

    return []


async def fetch_word_definition(word: str) -> list[str]:
    url = f"https://rae-api.com/api/words/{word}"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url=url)
            response.raise_for_status()
            data = response.json()

        meanings: list[str] = []
        for item in data.get("data", {}).get("senses", []):
            meaning = item.get("raw")
            if meaning:
                meanings.append(meaning)
        return meanings
    except Exception:
        return []


async def fetch_word_etymology(word: str, language: str = "es") -> Optional[str]:
    url = f"https://{language}.wiktionary.org/api/rest_v1/page/definition/{word}"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url=url)
            response.raise_for_status()
            data = response.json()
    except Exception:
        return None

    flattened = _collect_text_values(data)
    etymology_lines = [
        line for line in flattened if "etym" in line.lower() or "origin" in line.lower()
    ]
    if etymology_lines:
        return " ".join(etymology_lines[:3])

    if flattened:
        return " ".join(flattened[:3])

    return None


def _collect_text_values(value: Any) -> list[str]:
    collected: list[str] = []

    if isinstance(value, str):
        compact = " ".join(value.split())
        if compact:
            collected.append(compact)
        return collected

    if isinstance(value, list):
        for item in value:
            collected.extend(_collect_text_values(item))
        return collected

    if isinstance(value, dict):
        for item in value.values():
            collected.extend(_collect_text_values(item))
        return collected

    return collected


async def find_false_friend(word: str) -> Optional[str]:
    csv_path = PROJECT_ROOT / "false_friends.csv"
    df = pd.read_csv(csv_path, sep=";")
    false_friend_row = df[df["spanish_word"].str.lower() == word.lower()]
    if false_friend_row.empty:
        return None
    return str(false_friend_row.iloc[0]["english_false_friend"])


async def find_etymology_differences(
    spanish_word: str,
    english_false_friend: str,
    spanish_etymology: str,
    false_friend_etymology: str,
    llm,
) -> Optional[EtymologyDifference]:
    if not llm or not llm.enabled:
        return None

    user_prompt = EtymologyPrompts.build_differences_user_prompt(
        spanish_word=spanish_word,
        english_false_friend=english_false_friend,
        spanish_etymology=spanish_etymology,
        english_etymology=false_friend_etymology,
    )

    return await llm.structured_output(
        system_prompt=EtymologyPrompts.DIFFERENCES_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        expected_output=EtymologyDifference,
    )

