import asyncio

from langgraph.graph import END, START, StateGraph

from .groq_connector import GroqLLM
from .nodes import (
    node_etymology_comparison,
    node_false_friend_etymology,
    node_find_false_friend,
    node_generate_mnemonics,
    node_lookup_word,
    node_spanish_etymology_lookup,
    route_false_friend_branch,
)
from .schemas import EtymologyResult, EtymologyState


def build_graph():
    graph_builder = StateGraph(EtymologyState)

    graph_builder.add_node("lookup_word", node_lookup_word)
    graph_builder.add_node("spanish_etymology_lookup", node_spanish_etymology_lookup)
    graph_builder.add_node("find_false_friend", node_find_false_friend)
    graph_builder.add_node("false_friend_etymology", node_false_friend_etymology)
    graph_builder.add_node("etymology_comparison", node_etymology_comparison)
    graph_builder.add_node("generate_mnemonics", node_generate_mnemonics)

    graph_builder.add_edge(START, "lookup_word")
    graph_builder.add_edge("lookup_word", "spanish_etymology_lookup")
    graph_builder.add_edge("spanish_etymology_lookup", "find_false_friend")
    graph_builder.add_conditional_edges(
        "find_false_friend",
        route_false_friend_branch,
        {
            "has_false_friend": "false_friend_etymology",
            "no_false_friend": "generate_mnemonics",
        },
    )
    graph_builder.add_edge("false_friend_etymology", "etymology_comparison")
    graph_builder.add_edge("etymology_comparison", "generate_mnemonics")
    graph_builder.add_edge("generate_mnemonics", END)

    return graph_builder.compile()


def _result_from_state(state: EtymologyState) -> EtymologyResult:
    return EtymologyResult(
        word=state.spanish_word,
        meaning=state.meaning,
        translation=state.translation,
        mnemonics=state.mnemonics or "",
        is_false_friend=state.is_false_friend,
        false_friend=state.english_false_friend,
        spanish_etymology=state.spanish_etymology,
        english_false_friend_etymology=state.english_false_friend_etymology,
        common_origin_etymology=state.common_origin_etymology,
        spanish_divergence=state.spanish_divergence,
        english_divergence=state.english_divergence,
        warnings=state.warnings,
        sources=state.sources,
    )


async def run_pipeline(word: str, llm: GroqLLM | None = None) -> EtymologyResult:
    graph = build_graph()
    initial = EtymologyState(spanish_word=word.strip().lower(), llm=llm)
    final_state = await graph.ainvoke(initial)

    if isinstance(final_state, EtymologyState):
        state = final_state
    else:
        state = EtymologyState.model_validate(final_state)
    return _result_from_state(state)


def run_pipeline_sync(word: str, llm: GroqLLM | None = None) -> EtymologyResult:
    return asyncio.run(run_pipeline(word=word, llm=llm))
