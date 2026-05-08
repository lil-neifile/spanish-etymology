from .schemas import EtymologyState
from .linguistics import fetch_word_translation, fetch_word_definition, find_false_friend, find_etymology_differences

async def node_lookup_word(state: EtymologyState):
    word = state['spanish_word']
    translation = await fetch_word_translation(word)
    definition = await fetch_word_definition(word)
    return {"translation": translation, "definition": definition}

def node_spanish_etymology_lookup(state: EtymologyState):
    pass

async def node_find_false_friend(state: EtymologyState) -> EtymologyState:
    word = state['spanish_word']
    false_friend = await find_false_friend(word)
    state["english_false_friend"] = false_friend
    state["is_false_friend"] = false_friend is not None
    return state

async def node_false_friend_etymology(state: EtymologyState):
    english_false_friend_etymology = state['english_false_friend_etymology']
    spanish_etymology = state['spanish_etymology']
    pass

def node_etymology_comparison(state:EtymologyState):
    differences = await find_etymology_differences(spanish_etymology, english_false_friend_etymology, llm)
    pass

def node_generate_mnemonics(state: EtymologyState):
    pass

# ALL THE NODES MUST RETURN STATE
# finish structured output for chatgroq
# change state from TypeDict to pydantic model BaseModel