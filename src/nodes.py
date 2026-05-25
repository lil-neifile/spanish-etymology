from .linguistics import (
    fetch_word_definition,
    fetch_word_etymology,
    fetch_word_translation,
    find_etymology_differences,
    find_false_friend,
)
from .prompts import EtymologyPrompts
from .schemas import EtymologyDifference, EtymologyState, MnemonicResponse


def _groq_fallback_warning(llm: object, context: str) -> str:
    reason = "unknown reason"
    if llm is None:
        reason = "no LLM instance provided"
    else:
        unavailable_reason = getattr(llm, "unavailable_reason", "")
        last_error = getattr(llm, "last_error", "")
        if unavailable_reason:
            reason = unavailable_reason
        elif last_error:
            reason = last_error
    reason = " ".join(str(reason).split())
    if len(reason) > 220:
        reason = reason[:217] + "..."
    return f"Groq LLM unavailable ({reason}), used {context}."


async def node_lookup_word(state: EtymologyState) -> dict:
    word = state.spanish_word
    translation = await fetch_word_translation(word)
    definition = await fetch_word_definition(word)

    updates = {
        "translation": translation,
        "meaning": definition,
        "sources": state.sources + ["dictionaryapi", "rae-api"],
    }
    if not definition:
        updates["warnings"] = state.warnings + ["No definition found from RAE API."]
    return updates


async def node_spanish_etymology_lookup(state: EtymologyState) -> dict:
    etymology = await fetch_word_etymology(state.spanish_word, language="es")
    updates = {
        "spanish_etymology": etymology,
        "sources": state.sources + ["es-wiktionary"],
    }
    if not etymology:
        updates["warnings"] = state.warnings + ["No Spanish etymology found."]
    return updates


async def node_find_false_friend(state: EtymologyState) -> dict:
    false_friend = await find_false_friend(state.spanish_word)
    return {
        "english_false_friend": false_friend,
        "is_false_friend": false_friend is not None,
        "sources": state.sources + ["false-friends-csv"],
    }


async def node_false_friend_etymology(state: EtymologyState) -> dict:
    false_friend = state.english_false_friend
    if not false_friend:
        return {}

    english_etymology = await fetch_word_etymology(false_friend, language="en")
    updates = {
        "english_false_friend_etymology": english_etymology,
        "sources": state.sources + ["en-wiktionary"],
    }
    if not english_etymology:
        updates["warnings"] = state.warnings + [
            f"No English etymology found for false friend '{false_friend}'."
        ]
    return updates


async def node_etymology_comparison(state: EtymologyState) -> dict:
    if not state.is_false_friend:
        return {}

    if not state.spanish_etymology or not state.english_false_friend_etymology:
        return {
            "common_origin_etymology": "Not enough etymology data to compare origins.",
            "english_divergence": "Unavailable.",
            "spanish_divergence": "Unavailable.",
        }

    differences = await find_etymology_differences(
        spanish_word=state.spanish_word,
        english_false_friend=state.english_false_friend or "",
        spanish_etymology=state.spanish_etymology,
        false_friend_etymology=state.english_false_friend_etymology,
        llm=state.llm,
    )

    if not differences:
        return {
            "common_origin_etymology": "Likely shared historical root (LLM unavailable).",
            "english_divergence": "English meaning drifted independently over time.",
            "spanish_divergence": "Spanish meaning specialized within Spanish usage.",
            "warnings": state.warnings + [
                _groq_fallback_warning(state.llm, "heuristic etymology comparison")
            ],
        }

    if isinstance(differences, EtymologyDifference):
        return {
            "common_origin_etymology": differences.common_origin,
            "english_divergence": differences.english_divergence,
            "spanish_divergence": differences.spanish_divergence,
        }
    return {}


async def node_generate_mnemonics(state: EtymologyState) -> dict:
    if state.llm and state.llm.enabled:
        prompt = EtymologyPrompts.build_mnemonic_user_prompt(
            spanish_word=state.spanish_word,
            meanings=state.meaning,
            translation=state.translation,
            false_friend=state.english_false_friend,
        )
        structured = await state.llm.structured_output(
            system_prompt=EtymologyPrompts.MNEMONIC_SYSTEM_PROMPT,
            user_prompt=prompt,
            expected_output=MnemonicResponse,
        )
        if structured:
            return {"mnemonics": structured.mnemonic}

    fallback = (
        f"Think '{state.spanish_word}' -> {', '.join(state.translation[:2]) or 'core meaning'}'. "
        "Use it in one sentence today to lock it in memory."
    )
    return {
        "mnemonics": fallback,
        "warnings": state.warnings + [_groq_fallback_warning(state.llm, "fallback mnemonic")],
    }


def route_false_friend_branch(state: EtymologyState) -> str:
    return "has_false_friend" if state.is_false_friend else "no_false_friend"