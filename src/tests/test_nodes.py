import json
import os

import pytest

from src.nodes import (
    find_infinitive,
    node_etymology_comparison,
    node_false_friend_etymology,
    node_find_false_friend,
    node_generate_mnemonics,
    node_lookup_word,
    node_spanish_etymology_lookup,
)


SAMPLE_WORD = "embarazada"
LOOKUP_SAMPLE_WORD = "empezar"


def _print_state(node_name: str, state: dict) -> None:
    print(f"\n{'=' * 80}")
    print(f"{node_name} output")
    print(f"{'=' * 80}")
    print(json.dumps(state, ensure_ascii=False, indent=2, default=str))


async def _build_false_friend_state() -> dict:
    state = {"spanish_word": SAMPLE_WORD, "infinitive": SAMPLE_WORD}
    state = await node_find_false_friend(state)
    return state


async def _build_comparison_ready_state() -> dict:
    state = {"spanish_word": SAMPLE_WORD, "infinitive": SAMPLE_WORD}
    state = await node_spanish_etymology_lookup(state)
    state = await node_find_false_friend(state)
    state = await node_false_friend_etymology(state)
    return state


requires_dictionary_key = pytest.mark.skipif(
    not os.getenv("DICTIONARY_API_KEY"),
    reason="DICTIONARY_API_KEY is required for live dictionary API calls.",
)

requires_groq_key = pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="GROQ_API_KEY is required for live LLM calls.",
)


@pytest.mark.asyncio
async def test_find_infinitive_node_shows_state() -> None:
    state = {"spanish_word": "hablando"}

    result = await find_infinitive(state)
    _print_state("find_infinitive", result)

    assert result["infinitive"]


@requires_dictionary_key
@pytest.mark.asyncio
async def test_lookup_word_node_shows_state() -> None:
    state = {"spanish_word": LOOKUP_SAMPLE_WORD, "infinitive": LOOKUP_SAMPLE_WORD}

    result = await node_lookup_word(state)
    _print_state("node_lookup_word", result)

    assert result["translation"]
    assert result["definition"]


@pytest.mark.asyncio
async def test_spanish_etymology_lookup_node_shows_state() -> None:
    state = {"spanish_word": SAMPLE_WORD, "infinitive": SAMPLE_WORD}

    result = await node_spanish_etymology_lookup(state)
    _print_state("node_spanish_etymology_lookup", result)

    assert result["spanish_etymology"]


@pytest.mark.asyncio
async def test_find_false_friend_node_shows_state() -> None:
    state = {"spanish_word": SAMPLE_WORD, "infinitive": SAMPLE_WORD}

    result = await node_find_false_friend(state)
    _print_state("node_find_false_friend", result)

    assert result["is_false_friend"] is True
    assert result["english_false_friend"]


@pytest.mark.asyncio
async def test_false_friend_etymology_node_shows_state() -> None:
    state = await _build_false_friend_state()

    result = await node_false_friend_etymology(state)
    _print_state("node_false_friend_etymology", result)

    assert result["english_false_friend_etymology"]


@requires_groq_key
@pytest.mark.asyncio
async def test_etymology_comparison_node_shows_state() -> None:
    state = await _build_comparison_ready_state()

    result = await node_etymology_comparison(state)
    _print_state("node_etymology_comparison", result)

    assert result["common_origin_etymology"]
    assert result["english_divergence"]
    assert result["spanish_divergence"]


@requires_groq_key
@pytest.mark.asyncio
async def test_generate_mnemonics_node_shows_state() -> None:
    state = {"spanish_word": SAMPLE_WORD, "infinitive": SAMPLE_WORD}
    state = await node_spanish_etymology_lookup(state)

    result = await node_generate_mnemonics(state)
    _print_state("node_generate_mnemonics", result)

    assert result["mnemonics"]
