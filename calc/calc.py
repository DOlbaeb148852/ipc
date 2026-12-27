"""Разбор арифметических выражений без eval(): + - * / и скобки."""
import re

TOKEN = re.compile(r"\s*(?:([0-9]+(?:\.[0-9]+)?)|(\S))")
MAX_LEN = 200


def calc(text):
    if len(text) > MAX_LEN:
        raise ValueError("слишком длинное выражение")
    tokens = [number or op for number, op in TOKEN.findall(text)]
    pos = 0

    def take(*allowed):
        nonlocal pos
        if pos < len(tokens) and tokens[pos] in allowed:
            pos += 1
            return tokens[pos - 1]
        return None

    def expr():
        value = term()
        while op := take("+", "-"):
            value = value + term() if op == "+" else value - term()
        return value

    def term():
        value = factor()
        while op := take("*", "/"):
            right = factor()
            if op == "/" and right == 0:
                raise ValueError("деление на ноль")
            value = value * right if op == "*" else value / right
        return value

    def factor():
        nonlocal pos
        if take("-"):
            return -factor()
        if take("("):
            value = expr()
            if not take(")"):
                raise ValueError("нет закрывающей скобки")
            return value
        if pos < len(tokens) and tokens[pos][0] in "0123456789":
            pos += 1
            token = tokens[pos - 1]
            return float(token) if "." in token else int(token)
        raise ValueError("ожидалось число")

    try:
        result = expr()
    except OverflowError:
        raise ValueError("слишком большое число") from None
    if pos != len(tokens):
        raise ValueError("лишние символы")
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result
