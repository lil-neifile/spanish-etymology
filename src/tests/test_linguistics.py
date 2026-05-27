import src.linguistics as linguistics
from src.linguistics import fetch_word_translation, fetch_word_etymology, find_infinitive_form
import pytest

@pytest.mark.parametrize("word, expected", [
    ("empezar", ["comenzar : to start, to begin"]),
    ("libro", ["book", "books (in bookkeeping), accounts"]),
    ("casa", ['house', 'hogar : home', 'home (in sports)']),
])
@pytest.mark.asyncio
async def test_fetch_word_translation(word, expected):
    translation = await fetch_word_translation(word)
    assert translation == expected

@pytest.mark.parametrize("word", ["empezar"])
@pytest.mark.asyncio
async def test_show_fetch_word_etymology(word):
    result = await fetch_word_etymology(word, "english")

    print(f"\n{'=' * 60}")
    print(result)

    
@pytest.mark.parametrize(
    "word",
    [
        "empezaron",  # empezar
        "hablando",   # hablar
        "comieron",   # comer
        "vivimos",    # vivir
    ],
)
def test_show_find_infinitive_form_outputs(word: str) -> None:
    result = find_infinitive_form(word)

    print(f"\n{'=' * 60}")
    print(f"find_infinitive_form({word!r})")
    print(f"{'=' * 60}")
    print(f"type: {type(result).__name__}")
    print(result)

    # Lightweight sanity check so the test is meaningful.
    assert isinstance(result, str) and len(result) > 0
