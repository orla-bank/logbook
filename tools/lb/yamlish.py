from __future__ import annotations

_SPECIAL = set(':#[],"')


class YamlishError(ValueError):
    def __init__(self, message: str, line: int = 0):
        super().__init__("line %d: %s" % (line, message) if line else message)
        self.line = line


def _parse_quoted(raw: str, line: int) -> str:
    out = []
    i = 1
    while i < len(raw):
        ch = raw[i]
        if ch == "\\":
            if i + 1 >= len(raw) or raw[i + 1] not in '"\\':
                raise YamlishError("unsupported escape", line)
            out.append(raw[i + 1])
            i += 2
            continue
        if ch == '"':
            if raw[i + 1:].strip():
                raise YamlishError("text after closing quote", line)
            return "".join(out)
        out.append(ch)
        i += 1
    raise YamlishError("unterminated quoted string", line)


def _parse_plain(raw: str, line: int) -> str:
    if raw[:1] in ("{", "|", ">", "&", "*", "!", "'"):
        raise YamlishError("unsupported scalar", line)
    return raw


def _parse_scalar(raw: str, line: int) -> str:
    raw = raw.strip()
    if raw.startswith('"'):
        return _parse_quoted(raw, line)
    return _parse_plain(raw, line)


def _parse_value(raw: str, line: int):
    raw = raw.strip()
    if raw.startswith("["):
        if not raw.endswith("]"):
            raise YamlishError("unterminated list", line)
        inner = raw[1:-1].strip()
        if not inner:
            return []
        items = []
        for part in inner.split(","):
            part = part.strip()
            if not part or part.startswith(("[", '"')):
                raise YamlishError("unsupported list item", line)
            items.append(_parse_plain(part, line))
        return items
    return _parse_scalar(raw, line)


def _split_pair(text: str, line: int):
    key, sep, rest = text.partition(":")
    if not sep or not key or key != key.strip() or " " in key:
        raise YamlishError("expected key: value", line)
    if rest and not rest.startswith(" "):
        raise YamlishError("expected a space after the colon", line)
    return key, rest.strip()


def loads(text: str) -> dict:
    lines = text.split("\n")
    data: dict = {}
    current_list = None
    current_item = None
    for number, raw in enumerate(lines, start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[0] != " ":
            current_list = None
            current_item = None
            key, rest = _split_pair(raw, number)
            if key in data:
                raise YamlishError("duplicate key", number)
            if rest == "":
                current_list = []
                data[key] = current_list
            else:
                data[key] = _parse_value(rest, number)
            continue
        if current_list is None:
            raise YamlishError("unexpected indentation", number)
        if raw.startswith("  - "):
            key, rest = _split_pair(raw[4:], number)
            current_item = {key: _parse_scalar(rest, number) if rest else ""}
            current_list.append(current_item)
            continue
        if raw.startswith("    ") and raw[4] != " " and current_item is not None:
            key, rest = _split_pair(raw[4:], number)
            if key in current_item:
                raise YamlishError("duplicate key", number)
            current_item[key] = _parse_scalar(rest, number) if rest else ""
            continue
        raise YamlishError("unsupported structure", number)
    return data


def _format_scalar(value) -> str:
    if not isinstance(value, str):
        raise YamlishError("only string scalars are supported")
    if "\n" in value or "\r" in value:
        raise YamlishError("line breaks are not supported")
    needs_quotes = (
        value == ""
        or value != value.strip()
        or any(ch in _SPECIAL for ch in value)
        or value[0] in "{|>&*!'"
    )
    if not needs_quotes:
        return value
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _format_list_item(value) -> str:
    if not isinstance(value, str):
        raise YamlishError("only string scalars are supported")
    if "\n" in value or "\r" in value:
        raise YamlishError("line breaks are not supported")
    if (
        value == ""
        or value != value.strip()
        or any(ch in value for ch in ",[]")
        or value[0] in "\"{|>&*!'"
    ):
        raise YamlishError("list items must be plain scalars")
    return value


def dumps(data: dict, key_order: list) -> str:
    ordered = [k for k in key_order if k in data]
    ordered += [k for k in data if k not in key_order]
    out = []
    for key in ordered:
        value = data[key]
        if isinstance(value, list) and value and isinstance(value[0], dict):
            out.append("%s:" % key)
            for item in value:
                pairs = list(item.items())
                if not pairs:
                    raise YamlishError("empty map item")
                for index, (k, v) in enumerate(pairs):
                    prefix = "  - " if index == 0 else "    "
                    out.append("%s%s: %s" % (prefix, k, _format_scalar(v)))
        elif isinstance(value, list):
            out.append("%s: [%s]" % (key, ", ".join(_format_list_item(v) for v in value)))
        else:
            out.append("%s: %s" % (key, _format_scalar(value)))
    return "\n".join(out) + "\n" if out else ""
