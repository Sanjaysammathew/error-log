def validate_username(value: str) -> str:
    if not value or not value[0].isalpha():
        raise ValueError("Username must start with a letter.")
    if any(
        not (
            character.isalpha()
            or character.isnumeric()
            or character in "._ "
        )
        for character in value
    ):
        raise ValueError(
            "Username may contain only letters, numbers, dots, underscores, and spaces."
        )
    return value


def validate_title(value: str | None) -> str | None:
    if value is not None and not any(character.isalpha() for character in value):
        raise ValueError("Title must contain at least one letter.")
    return value


def validate_text_has_alphanumeric(
    value: str | None, field_name: str
) -> str | None:
    if value and not any(character.isalnum() for character in value):
        raise ValueError(f"{field_name} must contain at least one letter or number.")
    return value
