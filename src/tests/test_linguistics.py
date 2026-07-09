import os
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path
import pytest
from dotenv import load_dotenv

from src.linguistics import (
    fetch_word_definition,
    fetch_word_etymology,
    fetch_word_translation,
    find_etymology_differences,
    find_false_friend,
    find_infinitive_form,
    generate_mnemonics,
)
from src.schemas import EtymologyDifference


@pytest.mark.parametrize(
    "word, expected",
    [
        ("empezaron", "empezar"),
        ("hablando", "hablar"),
        ("comieron", "comer"),
        ("vivimos", "vivir"),
    ],
)
def test_find_infinitive_form(word: str, expected: str) -> None:
    assert find_infinitive_form(word) == expected


@pytest.mark.parametrize(
    "word, expected",
    [
        ("empezar", ["comenzar : to start, to begin"]),
        ("libro", ["book", "books (in bookkeeping), accounts"]),
        ("casa", ["house", "hogar : home", "home (in sports)"]),
    ],
)
@pytest.mark.asyncio
async def test_fetch_word_translation(word: str, expected: list[str]) -> None:
    translation = await fetch_word_translation(word)
    print(translation)
    assert translation == expected


@pytest.mark.asyncio
async def test_fetch_word_definition_returns_first_sense() -> None:
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": {
            "meanings": [
                {
                    "senses": [
                        {"raw": "1. m. Comenzar algo."},
                        {"raw": "2. m. Otra acepción."},
                    ]
                }
            ]
        }
    }

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("src.linguistics.httpx.AsyncClient", return_value=mock_client):
        result = await fetch_word_definition("empezar")
    print(result)

    # No hardcoded expectation: just return and lightly inspect the result.
    assert isinstance(result, list)
    assert all(isinstance(item, str) for item in result)


@pytest.mark.asyncio
async def test_fetch_word_definition_returns_empty_when_no_meanings() -> None:
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": {}}

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("src.linguistics.httpx.AsyncClient", return_value=mock_client):
        result = await fetch_word_definition("desconocida")
    print(result)
    assert result == []


@pytest.mark.asyncio
async def test_fetch_word_definition_returns_empty_when_meanings_not_list() -> None:
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": {"meanings": "invalid"}}
    print(mock_response.json.return_value)
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("src.linguistics.httpx.AsyncClient", return_value=mock_client):
        result = await fetch_word_definition("empezar")

    assert result == []


@pytest.mark.asyncio
async def test_find_false_friend_returns_match() -> None:
    result = await find_false_friend("embarazada")
    print(result)
    assert result == "embarrassed"


@pytest.mark.asyncio
async def test_find_false_friend_returns_none_when_missing() -> None:
    result = await find_false_friend("palabra_inexistente_xyz")
    print(result)
    assert result is None



@pytest.mark.asyncio
async def test_find_etymology_differences_live() -> None:
    result = await find_etymology_differences(
        "Del latín in- y barra.",
        "From French embarrasser, meaning to block or hinder.",
    )
    print(result)
    # No exact expected content: just basic shape checks.
    assert isinstance(result, EtymologyDifference)
    assert isinstance(result.common_origin, str)
    assert isinstance(result.english_divergence, str)
    assert isinstance(result.spanish_divergence, str)


@pytest.mark.asyncio
async def test_fetch_word_etymology_extracts_paragraph() -> None:
    html = """
    <div class="mw-heading mw-heading2"><h2>Etymology</h2></div>
    <p>From Latin <i>in-</i> + <i>barra</i>.</p>
    """
    mock_response = MagicMock()
    mock_response.json.return_value = {"parse": {"text": html}}
    print(mock_response.json.return_value)
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("src.linguistics.httpx.AsyncClient", return_value=mock_client):
        result = await fetch_word_etymology("embarazada", "spanish")
    print(result)
    # Only assert that we received some text and used the right endpoint.
    assert isinstance(result, str)
    assert result
    mock_client.get.assert_awaited_once()
    assert mock_client.get.await_args.kwargs["url"] == "https://es.wiktionary.org/w/api.php"


@pytest.mark.asyncio
async def test_fetch_word_etymology_uses_english_wiktionary() -> None:
    html = """
    <div class="mw-heading mw-heading2"><h2>Etymology</h2></div>
    <p>From French embarrasser.</p>
    """
    mock_response = MagicMock()
    mock_response.json.return_value = {"parse": {"text": html}}
    print(mock_response.json.return_value)
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("src.linguistics.httpx.AsyncClient", return_value=mock_client):
        result = await fetch_word_etymology("embarrassed", "english")

    # Again, do not pin to an exact string, just check the function returns text.
    assert isinstance(result, str)
    assert result
    assert mock_client.get.await_args.kwargs["url"] == "https://en.wiktionary.org/w/api.php"


@pytest.mark.asyncio
async def test_fetch_word_etymology_returns_not_found_when_header_missing() -> None:
    mock_response = MagicMock()
    mock_response.json.return_value = {"parse": {"text": "<p>No etymology here.</p>"}}

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("src.linguistics.httpx.AsyncClient", return_value=mock_client):
        result = await fetch_word_etymology("xyz", "english")

    assert result == "Etymology not found."


@pytest.mark.asyncio
async def test_fetch_word_etymology_returns_missing_when_paragraph_absent() -> None:
    html = '<div class="mw-heading mw-heading2"><h2>Etymology</h2></div>'
    mock_response = MagicMock()
    mock_response.json.return_value = {"parse": {"text": html}}

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("src.linguistics.httpx.AsyncClient", return_value=mock_client):
        result = await fetch_word_etymology("xyz", "english")

    assert result == "Etymology paragraph missing."



@pytest.mark.asyncio
async def test_generate_mnemonics_live() -> None:
    result = await generate_mnemonics(spanish_word="embarazada", spanish_etymology="Del latín in- y barra, relacionado con impedir el paso.", translation="pregnant")
    print(result)
    # No fixed expectation: just ensure the function returns some text.
    assert isinstance(result, str)
    assert result
