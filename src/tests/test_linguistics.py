from src.linguistics import find_false_friend, fetch_word_translation, fetch_word_definition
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