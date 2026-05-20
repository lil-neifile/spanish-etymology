import asyncio

from src.linguistics import find_false_friend
from src.nodes import route_false_friend_branch
from src.schemas import EtymologyState


def test_find_false_friend_found():
    result = asyncio.run(find_false_friend("actual"))
    assert result == "actual"


def test_find_false_friend_not_found():
    result = asyncio.run(find_false_friend("palabra_inexistente"))
    assert result is None


def test_route_false_friend_branch_has_false_friend():
    state = EtymologyState(spanish_word="actual", is_false_friend=True)
    route = route_false_friend_branch(state)
    assert route == "has_false_friend"


def test_route_false_friend_branch_no_false_friend():
    state = EtymologyState(spanish_word="casa", is_false_friend=False)
    route = route_false_friend_branch(state)
    assert route == "no_false_friend"