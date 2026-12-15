def validate_username(value: str) -> str:
    value = value.strip()
    if len(value) < 1 or len(value) > 50 or not value or not value[0].isalpha():
        raise ValueError("Username must be 1–50 characters and start with a letter.")
    if any(
        not (character.isalpha() or character.isnumeric() or character in "._ ")
        for character in value
    ):
        raise ValueError(
            "Username may contain only letters, numbers, dots, underscores, and spaces."
        )
    if any(a in "._ " and b in "._ " for a, b in zip(value, value[1:], strict=False)):
        raise ValueError("Username cannot contain two symbols in a row.")
    return value


def validate_title(value: str | None) -> str | None:
    if value is not None:
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty or whitespace-only.")
        if any(
            not (
                character.isalnum()
                or character == " "
                or character in ".,!?'\"()-_:;/&@+#%"
            )
            for character in value
        ):
            raise ValueError(
                "Title may contain letters, numbers, spaces, and "
                "common punctuation only."
            )
        if not any(character.isalpha() for character in value):
            raise ValueError("Title must contain at least one letter.")
        return value[:1].upper() + value[1:]
    return value


def validate_description(value: str | None) -> str | None:
    if value is None or len(value) < 10 or sum(c.isalpha() for c in value) < 3:
        raise ValueError(
            "Description must be 10–255 characters and contain at least 3 letters."
        )
    return value


def validate_department(value: str | None) -> str | None:
    if value is None or value == "":
        return value
    if len(value) < 2 or len(value) > 100 or sum(c.isalpha() for c in value) < 2:
        raise ValueError(
            "Department must be 2–100 characters and contain at least 2 letters."
        )
    if not all(c.isalnum() or c in " &-" for c in value):
        raise ValueError(
            "Department may contain only letters, numbers, spaces, & and hyphens."
        )
    return value


def validate_password(value: str | None) -> str | None:
    if value is not None and (
        not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value)
    ):
        raise ValueError("Password must contain at least one letter and one number.")
    return value


def validate_text_has_alphanumeric(value: str | None, field_name: str) -> str | None:
    if value and not any(character.isalnum() for character in value):
        raise ValueError(f"{field_name} must contain at least one letter or number.")
    return value
