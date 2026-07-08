from langgraph.graph import StateGraph
from src.schemas import EtymologyState
from src.nodes import find_infinitive, node_lookup_word, node_spanish_etymology_lookup, node_find_false_friend, node_false_friend_etymology, node_etymology_comparison, node_generate_mnemonics
 
graph = StateGraph(EtymologyState)

graph.set_entry_point("find_infinitive", find_infinitive)


graph.add_node("lookup_word", node_lookup_word)
graph.add_node("spanish_etymology_lookup", node_spanish_etymology_lookup)
graph.add_node("find_false_friend", node_find_false_friend)
graph.add_node("false_friend_etymology", node_false_friend_etymology)
graph.add_node("etymology_comparison", node_etymology_comparison)
graph.add_node("generate_mnemonics", node_generate_mnemonics)

graph.add_edge("find_infinitive", "lookup_word")
graph.add_edge("lookup_word", "spanish_etymology_lookup")



