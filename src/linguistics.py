from dotenv import load_dotenv
from pathlib import Path
import os
import httpx
from typing import List
import pandas as pd
from .schemas import EtymologyDifference
from .prompts import EtymologyPrompts
from bs4 import BeautifulSoup
import spacy
from .groq_connector import llm

load_dotenv()
DICTIONARY_API_KEY = os.getenv("DICTIONARY_API_KEY")

en_wiktionary_url = "https://en.wiktionary.org/w/api.php"
es_wiktionary_url = "https://es.wiktionary.org/w/api.php"
HEADERS = {"User-Agent": "SpanishEty/0.1 (lilischreiner3@gmail.com)"}

nlp = spacy.load("es_core_news_sm")
lemmatizer = nlp.get_pipe("lemmatizer")


# find the words's infinitive form
def find_infinitive_form(word: str) -> str:
    # might return the same word if failed to find the infinitive form, in that case the word is not in the dictionary
    doc = nlp(word)
    return lemmatizer(doc)[0].lemma_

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

    meanings_data = data.get("data", {}).get("meanings", [])
    if not isinstance(meanings_data, list):
        return []

    for meaning_block in meanings_data:
        if not isinstance(meaning_block, dict):
            continue

        senses = meaning_block.get("senses", [])
        if not isinstance(senses, list) or not senses:
            continue

        first_sense = senses[0]
        if isinstance(first_sense, dict):
            raw = first_sense.get("raw")
            if isinstance(raw, str) and raw.strip():
                return [raw]

    return []

async def find_false_friend(word: str) -> str | None:
    root_dir = Path(__file__).resolve().parent.parent
    false_friends_path = root_dir / "false_friends.csv"
    df = pd.read_csv(false_friends_path, sep=";")
    false_friend_row = df[df["spanish_word"] == word]
    if false_friend_row.empty:
        return None
    else:
        return false_friend_row.iloc[0]["english_false_friend"]

async def find_etymology_differences(spanish_etymology: str, english_false_friend_etymology: str) -> EtymologyDifference:
    prompt = EtymologyPrompts.DIFFERENCES_PROMPT
    response = await llm.structured_output(prompt, f"Spanish etymology: {spanish_etymology}\nEnglish false friend etymology: {english_false_friend_etymology}", EtymologyDifference)
    return response


async def fetch_word_etymology(word: str, language: str) -> str:
    # to search the word in the db we need to find a word that will match the etymology db
    # for example the word "embarassed" must be turned into "embarassment" to find the etymology

    # happy path

    params = {
        "action": "parse",
        "page": word,
        "format": "json",
        "formatversion": 2,
        "prop": "text",
    }


    async with httpx.AsyncClient() as client:
        r = await client.get(url=en_wiktionary_url if language == "english" else es_wiktionary_url, params=params, headers=HEADERS)
        data = r.json()
    html_content = data["parse"]["text"]

    soup = BeautifulSoup(html_content, "html.parser")
    
    # Locate the header by text, decoupled from dynamic ID schemas
    etymology_header = soup.find(
        lambda tag: tag.name in ["h2", "h3", "h4"] and "Etymology" in tag.get_text()
    )
    
    if not etymology_header:
        return "Etymology not found."

    # Navigate up to the MediaWiki heading container
    heading_container = etymology_header.parent
    
    # The actual explanation is always the immediate <p> sibling of the heading div
    etymology_paragraph = heading_container.find_next_sibling("p")
    
    if etymology_paragraph:
        # get_text() strips nested tags (<i>, <a>); replacing zero-width spaces (&#8206;)
        pure_text = etymology_paragraph.get_text(separator=" ", strip=True).replace("\u200e", "")
        return pure_text
        
    return "Etymology paragraph missing."

async def generate_mnemonics(spanish_word: str, spanish_etymology: str, translation: str) -> str:
    prompt = EtymologyPrompts.MNEMONICS_PROMPT
    response = await llm.generate_text(prompt, f"Spanish word: {spanish_word}, Spanish etymology: {spanish_etymology}, Translation: {translation}")
    return response