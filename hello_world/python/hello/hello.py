"""Builds hello messages."""


class BlankNameError(ValueError):
    """Raised when a name is blank."""


def message(name: str) -> str:
    """Returns "Hello, <name>!" for `name`, ignoring surrounding whitespace.

    Args:
        name: The name to say hello to.

    Returns:
        The message, for example "Hello, Ada!".

    Raises:
        BlankNameError: If `name` is blank.
    """
    name = name.strip()
    if not name:
        raise BlankNameError("name is blank")
    return f"Hello, {name}!"
