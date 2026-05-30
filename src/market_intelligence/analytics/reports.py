from collections.abc import Iterable


def insight_list_to_markdown(insights: Iterable[str]) -> str:
    return "\n".join(f"- {insight}" for insight in insights)
