"""Calculs et conversions, hors ligne et sans exécuter de code."""

from __future__ import annotations

import ast
import math
import operator
import re

from saturn import i18n
from saturn.i18n import N_

MAX_POWER = 1000
MAX_FACTORIAL = 170
CONSTANTS = {"pi": math.pi, "π": math.pi, "e": math.e, "tau": math.tau}
FUNCTIONS = {
    "sqrt": math.sqrt, "racine": math.sqrt, "abs": abs, "sin": math.sin, "cos": math.cos, "tan": math.tan,  # i18n: input
    "asin": math.asin, "acos": math.acos, "atan": math.atan, "ln": math.log, "log": math.log10, "log2": math.log2,
    "exp": math.exp, "arrondi": round, "round": round, "floor": math.floor, "ceil": math.ceil,  # i18n: input
    "rad": math.radians, "deg": math.degrees, "min": min, "max": max,
}
BINARY = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
}
#: Ce qui fait d'un texte un calcul, et non un nombre ou un nom d'appli.
LOOKS_LIKE = re.compile(r"[-+*/×÷^%()!]|" + "|".join(rf"\b{name}\b" for name in FUNCTIONS))


class NotACalculation(ValueError):
    pass


def evaluate(text: str) -> float | int | None:
    """Résultat, ou ``None`` si ce n'est pas un calcul."""
    source = text.strip().rstrip("=").strip()
    if not source or len(source) > 200 or not re.search(r"\d|\b(pi|tau|e)\b|π", source) or not LOOKS_LIKE.search(source):
        return None
    source = source.replace("×", "*").replace("÷", "/").replace("−", "-").replace("^", "**").replace(" ", "").replace("\xa0", "")
    source = re.sub(r"(?<=\d) (?=\d{3}\b)", "", source)  # 12 000
    if i18n.catalog(i18n.language())["decimal"] == ".":
        # English: "12,000" groups thousands; another comma is a decimal mark ("1,5"),
        # except in a function call, where it separates the arguments ("max(1,2)").
        source = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", source)
        if not re.search(r"[A-Za-z_]\(", source):
            source = re.sub(r"(?<=\d),(?=\d)", ".", source)
    elif "(" not in source:
        source = re.sub(r"(?<=\d),(?=\d)(?![^()]*;)", ".", source)
    else:
        source = re.sub(r"(?<=\d),(?=\d)", ".", source)
    source = source.replace(";", ",")
    source = re.sub(r"([\d.]+)\s*%\s*(?:de|of)\s*", r"(\1/100)*", source)  # i18n: input
    # « 150 + 20 % » : le pourcentage porte sur ce qui précède.
    plus = re.fullmatch(r"(.+?)\s*([-+])\s*([\d.]+)\s*%", source)
    if plus:
        source = f"({plus[1]})*(1{plus[2]}{plus[3]}/100)"
    source = re.sub(r"([\d.]+)\s*%(?!\s*[\d(])", r"(\1/100)", source)
    source = re.sub(r"(\d+)\s*!", r"__fact(\1)", source)
    try:
        tree = ast.parse(source, mode="eval")
        value = _node(tree.body)
    except (NotACalculation, SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError, RecursionError, MemoryError):
        return None
    if not isinstance(value, (int, float)) or abs(value) > 1e300 or value != value:
        return None
    return value


def _node(node: ast.AST) -> float | int:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.Name) and node.id.lower() in CONSTANTS:
        return CONSTANTS[node.id.lower()]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _node(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp):
        left, right = _node(node.left), _node(node.right)
        if isinstance(node.op, ast.Pow):
            # Ni nombres à des millions de chiffres, ni résultats complexes.
            if abs(right) > MAX_POWER or abs(left) > 1e100 or (left < 0 and right != int(right)):
                raise NotACalculation
            return left ** right
        if type(node.op) in BINARY:
            return BINARY[type(node.op)](left, right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        name = node.func.id.lower()
        arguments = [_node(argument) for argument in node.args]
        if name == "__fact" and len(arguments) == 1 and isinstance(arguments[0], int) and 0 <= arguments[0] <= MAX_FACTORIAL:
            return math.factorial(arguments[0])
        if name in FUNCTIONS and arguments:
            return FUNCTIONS[name](*arguments)
    raise NotACalculation


def _marks(text: str) -> str:
    """« 1,234.5 » de Python avec les séparateurs (milliers, décimales) de la langue."""
    data = i18n.catalog(i18n.language())
    return text.replace(",", "\0").replace(".", data["decimal"]).replace("\0", data["group"])


def show(value: float | int) -> str:
    """Nombre à afficher : séparateurs de la langue, sans décimales inutiles."""
    if isinstance(value, int) or (abs(value) < 1e15 and value == int(value)):
        text = f"{int(value):,}"
        return _marks(text if len(text) < 30 else f"{value:.6e}")
    if abs(value) >= 1e15 or abs(value) < 1e-6:
        return _marks(f"{value:.6g}")
    text = f"{value:,.10g}"
    return _marks(f"{value:.10g}" if "e" in text else text)


def plain(value: float | int) -> str:
    """Le même nombre, à coller ailleurs : sans séparateur de milliers, la marque décimale de la langue."""
    if isinstance(value, int) or (abs(value) < 1e15 and value == int(value)):
        return str(int(value))
    return f"{value:.10g}".replace(".", i18n.catalog(i18n.language())["decimal"])


# -- conversions ----------------------------------------------------------------------------

#: dimension → (facteur vers l'unité de base, noms). Le premier nom est celui affiché (en anglais,
#: traduit à l'affichage) ; les autres sont des mots compris dans ce qu'on tape, en français comme en anglais.
UNITS: dict[str, list[tuple[float, tuple[str, ...]]]] = {
    "length": [
        (1, ("m", "mètre", "metre", "meter")), (1000, ("km", "kilomètre", "kilometre", "kilometer")),  # i18n: input
        (0.01, ("cm", "centimètre", "centimetre")), (0.001, ("mm", "millimètre", "millimetre")), (1e-6, ("µm", "um", "micron")),  # i18n: input
        (1609.344, ("mi", "mile", "miles")), (0.3048, ("ft", "pied", "foot", "feet")), (0.0254, ("in", "pouce", "inch", "inches", '"')),  # i18n: input
        (0.9144, ("yd", "yard")), (1852, ("nmi", "mille marin", "milles marins", "nautical mile")),  # i18n: input
    ],
    "mass": [
        (1, ("kg", "kilo", "kilogramme", "kilogram")), (0.001, ("g", "gramme", "gram")), (1e-6, ("mg", "milligramme", "milligram")),  # i18n: input
        (1000, ("t", "tonne")),
        (0.45359237, ("lb", "livre", "pound", "lbs")), (0.028349523125, ("oz", "once", "ounce")), (6.35029318, ("st", "stone")),  # i18n: input
    ],
    "volume": [
        (1, ("l", "litre", "liter")), (0.01, ("cl", "centilitre", "centiliter")), (0.001, ("ml", "millilitre", "milliliter", "cm3", "cm³")),
        (0.1, ("dl", "décilitre", "decilitre", "deciliter")),  # i18n: input
        (1000, ("m3", "m³")), (3.785411784, ("gal", "gallon")), (0.2365882365, (N_("cup"), "tasse")), (0.0295735295625, ("fl oz", "floz")),  # i18n: input
        (0.473176473, ("pt", "pinte", "pint")),  # i18n: input
    ],
    "time": [
        (1, ("s", "sec", "seconde", "second")), (60, ("min", "minute")), (3600, ("h", "heure", "hour")),  # i18n: input
        (86400, (N_("d"), "j", "jour", "day")),  # i18n: input
        (604800, (N_("week"), "semaine", "sem")), (2629800, (N_("month"), "mois")),  # i18n: input
        (31557600, (N_("year"), "an", "année", "annee", "ans")), (0.001, ("ms", "milliseconde", "millisecond")),  # i18n: input
    ],
    "speed": [(1, ("m/s",)), (1 / 3.6, ("km/h", "kmh", "kph")), (0.44704, ("mph", "mi/h")), (0.514444444, ("kn", "nœud", "noeud", "knot"))],  # i18n: input
    "area": [
        (1, ("m2", "m²")), (1e6, ("km2", "km²")), (1e-4, ("cm2", "cm²")), (10000, ("ha", "hectare")), (4046.8564224, ("acre",)),
        (0.09290304, ("ft2", "ft²", "pied carré", "square foot")),  # i18n: input
    ],
    "data": [
        (1, (N_("B"), "o", "octet", "b", "byte")), (1e3, (N_("kB"), "ko", "kb")), (1e6, (N_("MB"), "Mo", "mb")),  # i18n: input
        (1e9, (N_("GB"), "Go", "gb")), (1e12, (N_("TB"), "To", "tb")), (1e15, (N_("PB"), "Po", "pb")),  # i18n: input
        (2**10, (N_("KiB"), "Kio", "kib")), (2**20, (N_("MiB"), "Mio", "mib")), (2**30, (N_("GiB"), "Gio", "gib")),  # i18n: input
        (2**40, (N_("TiB"), "Tio", "tib")), (0.125, ("bit", "bits")),  # i18n: input
        (125e3, ("Mbit", "mbits")), (125e6, ("Gbit", "gbits")),
    ],
    "pressure": [(1, ("Pa", "pascal")), (100, ("hPa", "mbar")), (1000, ("kPa",)), (1e5, ("bar",)), (101325, ("atm",)), (6894.757293168, ("psi",)), (133.322387415, ("mmHg",))],
    "energy": [(1, ("J", "joule")), (1000, ("kJ",)), (3600, ("Wh",)), (3.6e6, ("kWh",)), (4.184, ("cal", "calorie")), (4184, ("kcal",))],
    "angle": [(1, ("rad", "radian")), (math.pi / 180, ("°", "deg", "degré", "degre", "degree")), (math.pi / 200, ("gon", "grade"))],  # i18n: input
}
TEMPERATURES = {"°c": "C", "c": "C", "celsius": "C", "°f": "F", "f": "F", "fahrenheit": "F", "k": "K", "kelvin": "K"}
BASES = {"hex": 16, "hexadécimal": 16, "hexadecimal": 16, "hexa": 16, "bin": 2, "binaire": 2, "binary": 2, "oct": 8, "octal": 8,  # i18n: input
         "déc": 10, "décimal": 10, "decimal": 10, "dec": 10}  # i18n: input
CONVERSION = re.compile(r"^(.+?)\s*(?:\ben\b|\bvers\b|\bto\b|\bin\b(?=\s)|->|→|=)\s*(.+)$", re.IGNORECASE)  # i18n: input
QUANTITY = re.compile(r"^([-+]?[\d\s., ]*\d)\s*(.+)$")


def _lookup(name: str) -> tuple[str, float, str] | None:
    name = name.strip()
    fallback = None
    for dimension, units in UNITS.items():
        for factor, names in units:
            for known in names:
                if name == known:  # la casse compte d'abord : « Mo » et « mo »
                    return dimension, factor, names[0]
                low = name.lower()
                if fallback is None and low in {known.lower(), f"{known.lower()}s"} and len(low) > 1:
                    fallback = (dimension, factor, names[0])
                elif fallback is None and low == known.lower():
                    fallback = (dimension, factor, names[0])
    return fallback


def convert(text: str) -> tuple[float | int | str, str] | None:
    """(valeur, unité) pour « 10 km en miles », « 72 F en C », « 255 en hex ».

    L'unité est le nom anglais affiché : à traduire (``translated``) au moment de l'afficher."""
    match = CONVERSION.match(text.strip())
    if not match:
        return None
    left, target = match[1].strip(), match[2].strip()
    base = BASES.get(target.lower())
    if base is not None:
        return _base(left, base)
    quantity = QUANTITY.match(left)
    if not quantity:
        return None
    try:
        value = float(re.sub(r"[\s ]", "", quantity[1]).replace(",", "."))
    except ValueError:
        return None
    source = quantity[2].strip()
    if source.lower() in TEMPERATURES and target.lower() in TEMPERATURES:
        kelvin = {"C": value + 273.15, "F": (value - 32) * 5 / 9 + 273.15, "K": value}[TEMPERATURES[source.lower()]]
        unit = TEMPERATURES[target.lower()]
        result = {"C": kelvin - 273.15, "F": (kelvin - 273.15) * 9 / 5 + 32, "K": kelvin}[unit]
        return round(result, 4), "K" if unit == "K" else f"°{unit}"
    first, second = _lookup(source), _lookup(target)
    if first is None or second is None or first[0] != second[0]:
        return None
    return float(f"{value * first[1] / second[1]:.8g}"), second[2]


def _base(text: str, base: int) -> tuple[str, str] | None:
    try:
        number = int(text.replace(" ", ""), 0)
    except ValueError:
        return None
    if abs(number) > 1 << 256:
        return None
    return {16: hex(number), 2: bin(number), 8: oct(number), 10: str(number)}[base], ""
