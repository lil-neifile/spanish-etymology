from dotenv import load_dotenv
import os
import httpx
from typing import List
import pandas as pd
from .schemas import EtymologyDifference
from .prompts import EtymologyPrompts

load_dotenv()
DICTIONARY_API_KEY = os.getenv("DICTIONARY_API_KEY")


async def fetch_word_translation(word: str) -> list[str]:
    URL = f"https://dictionaryapi.com/api/v3/references/spanish/json/{word}?key={DICTIONARY_API_KEY}"
    async with httpx.AsyncClient() as client:
        r = await client.get(url=URL)
        data = r.json()
    translation = data[0]['shortdef']
    return translation


async def fetch_word_definition(word: str) -> List[str]:
    URL = f"https://rae-api.com/api/words/{word}"
    async with httpx.AsyncClient() as client:
        r = await client.get(url=URL)
        data = r.json()
    meanings: List[str] = []
    for item in data["data"]["senses"]:
        meaning: str = item["raw"]
        meanings.append(meaning)
    return meanings

async def find_false_friend(word: str) -> str | None:
    df = pd.read_csv("false_friends.csv")
    false_friend_row = df[df["spanish_word"] == word]
    if false_friend_row.empty:
        return None
    else:
        return false_friend_row.iloc[0]["english_false_friend"]

async def find_etymology_differences(shapish_etymology: str, false_friend_etymology: str, llm) -> EtymologyDifference:
    prompt = EtymologyPrompts.DIFFERENCES_PROMPT
    response = await llm.chat.completions.create(
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    return EtymologyDifference(
        common_origin=response["common_origin"],
        english_divergence=response["english_divergence"],
        spanish_divergence=response["spanish_divergence"]
    )

