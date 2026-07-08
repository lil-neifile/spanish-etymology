from .schemas import EtymologyState
from .linguistics import fetch_word_translation, fetch_word_definition, find_false_friend, find_etymology_differences, find_infinitive_form, fetch_word_etymology, generate_mnemonics

async def find_infinitive(state: EtymologyState):
    word = state['spanish_word']
    infinitive = find_infinitive_form(word)
    return {"infinitive": infinitive}

async def node_lookup_word(state: EtymologyState):
    word = state['infinitive']
    translation = await fetch_word_translation(word)
    definition = await fetch_word_definition(word)
    state["translation"], state["definition"] = translation, definition
    return state

async def node_spanish_etymology_lookup(state: EtymologyState):
    word = state['infinitive']
    spanish_etymology = await fetch_word_etymology(word, "spanish")
    state["spanish_etymology"] = spanish_etymology
    return state

async def node_find_false_friend(state: EtymologyState) -> EtymologyState:
    word = state['infinitive']
    false_friend = await find_false_friend(word)
    if false_friend is not None:
        state["english_false_friend"] = false_friend
        state["is_false_friend"] = True
    else:
        state["is_false_friend"] = False
    return state

async def node_false_friend_etymology(state: EtymologyState):
    english_false_friend = state['english_false_friend']
    english_false_friend_etymology = await fetch_word_etymology(english_false_friend, "english")
    state["english_false_friend_etymology"] = english_false_friend_etymology
    return state

async def node_etymology_comparison(state: EtymologyState):
    differences = await find_etymology_differences(state['spanish_etymology'], state['english_false_friend_etymology'])
    state["common_origin_etymology"] = differences.common_origin
    state["english_divergence"] = differences.english_divergence
    state["spanish_divergence"] = differences.spanish_divergence
    return state

async def node_generate_mnemonics(state: EtymologyState):
    mnemonics = await generate_mnemonics(state['spanish_etymology'])
    state["mnemonics"] = mnemonics
    return state

# ALL THE NODES MUST RETURN STATE
# finish structured output for chatgroq
# change state from TypeDict to pydantic model BaseModel