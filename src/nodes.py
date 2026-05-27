from .schemas import EtymologyState
from .linguistics import fetch_word_translation, fetch_word_definition, find_false_friend, find_etymology_differences, find_infinitive_form

async def find_infinitive(state: EtymologyState):
    word = state['spanish_word']
    infinitive = await find_infinitive_form(word)
    return {"infinitive": infinitive}

async def node_lookup_word(state: EtymologyState):
    word = state['infinitive']
    translation = await fetch_word_translation(word)
    definition = await fetch_word_definition(word)
    state["translation"], state["definition"] = translation, definition
    return state

def node_spanish_etymology_lookup(state: EtymologyState):
    word = state['infinitive']
    spanish_etymology = await fetch_word_etymology(word, "spanish")
    state["spanish_etymology"] = spanish_etymology
    return state

async def node_find_false_friend(state: EtymologyState) -> EtymologyState:
    word = state['infinitive']
    false_friend = await find_false_friend(word)
    state["english_false_friend"] = false_friend
    state["is_false_friend"] = false_friend is not None
    return state

async def node_false_friend_etymology(state: EtymologyState):
    english_false_friend_etymology = state['english_false_friend_etymology']
    english_etymology = await fetch_word_etymology(english_false_friend_etymology, "english")
    state["english_false_friend_etymology"] = english_etymology
    return state

async def node_etymology_comparison(state: EtymologyState):
    differences = await find_etymology_differences(spanish_etymology, english_false_friend_etymology, llm)
    pass

def node_generate_mnemonics(state: EtymologyState):
    pass

# ALL THE NODES MUST RETURN STATE
# finish structured output for chatgroq
# change state from TypeDict to pydantic model BaseModel