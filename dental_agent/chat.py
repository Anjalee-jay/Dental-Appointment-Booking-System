from __future__ import annotations

from typing import Iterable, List, Tuple

from langchain_core.messages import AIMessageChunk, BaseMessage, HumanMessage

from dental_agent.agent import dental_graph


def _truncate_history(history: List[BaseMessage], max_messages: int = 10) -> List[BaseMessage]:
    """Keep only recent messages to avoid exceeding token limits on free tiers."""
    if len(history) <= max_messages:
        return history
    return history[-max_messages:]


def run_turn(history: List[BaseMessage], user_input: str) -> Tuple[str, List[BaseMessage]]:
    updated_history = list(history)
    updated_history.append(HumanMessage(content=user_input))
    truncated_history = _truncate_history(updated_history, max_messages=10)

    response_chunks: list[str] = []
    final_messages: list[BaseMessage] | None = None

    for event_type, data in dental_graph.stream(
        {"messages": truncated_history},
        stream_mode=["messages", "values"],
        config={"recursion_limit": 20},
    ):
        if event_type == "messages":
            chunk, _meta = data
            if (
                isinstance(chunk, AIMessageChunk)
                and chunk.content
                and not getattr(chunk, "tool_calls", None)
            ):
                response_chunks.append(str(chunk.content))
        elif event_type == "values":
            final_messages = data.get("messages", [])

    return "".join(response_chunks).strip(), final_messages or updated_history


def stream_turn(history: List[BaseMessage], user_input: str) -> Iterable[str]:
    updated_history = list(history)
    updated_history.append(HumanMessage(content=user_input))
    truncated_history = _truncate_history(updated_history, max_messages=10)

    final_messages: list[BaseMessage] | None = None
    emitted = False

    for event_type, data in dental_graph.stream(
        {"messages": truncated_history},
        stream_mode=["messages", "values"],
        config={"recursion_limit": 20},
    ):
        if event_type == "messages":
            chunk, _meta = data
            if (
                isinstance(chunk, AIMessageChunk)
                and chunk.content
                and not getattr(chunk, "tool_calls", None)
            ):
                emitted = True
                yield str(chunk.content)
        elif event_type == "values":
            final_messages = data.get("messages", [])

    if final_messages is not None:
        history[:] = final_messages
    else:
        history[:] = updated_history

    if not emitted:
        yield ""