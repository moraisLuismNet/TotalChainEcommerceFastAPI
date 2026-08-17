from src.core.config.settings import settings


def clear_node_console():
    print("\n" * 50)


def render_title(title: str) -> str:
    line = "=" * 60
    return f"\n\n{line}\n{title}\n{line}"


def render_section(title: str, data: list[tuple[str, str]] | list[str]) -> None:
    print(render_title(title))
    for item in data:
        if isinstance(item, tuple):
            key, value = item
            print(f"{key}: {value}")
        else:
            print(item)
    print()


def required_env(var_name: str) -> str:
    value = getattr(settings, var_name, "") or ""
    if not value:
        print(f"[!] Missing required environment variable: {var_name}")
    return value


def is_interactive() -> bool:
    try:
        import sys

        return sys.stdin.isatty()
    except Exception:
        return False