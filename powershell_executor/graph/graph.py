from typing import Callable, Any, Optional, Type
from langgraph.constants import START, END
from langgraph.graph import StateGraph

def powershell_graph_builder(
    *,
    state_schema: Optional[Type[Any]] = None,
    config_schema: Optional[Type[Any]] = None,
    input: Optional[Type[Any]] = None,
    output: Optional[Type[Any]] = None,
    impl: list[tuple[str, Callable]],
) -> StateGraph:
    builder = StateGraph(
        state_schema, config_schema=config_schema, input=input, output=output
    )

    nodes_by_name = {name: imp for name, imp in impl}

    builder.add_node("powershell_bot", nodes_by_name["powershell_bot"])
    builder.add_node("run_command", nodes_by_name["run_command"])

    builder.add_edge(START, "powershell_bot")
    builder.add_conditional_edges(
        "powershell_bot",
        nodes_by_name["is_user_query_satisfied"],
        ["run_command", END],
    )

    return builder