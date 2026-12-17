import re

NUMBER_PATTERN = re.compile(r"\d+(?:\.\d+)?")
MARKUP_PATTERN = re.compile(r"\[([^\]|]*)(?:\|([^\]]*))?\]")
TAG_PATTERN = re.compile(r"\s*\((?:implicit|enchant|rune|crafted|fractured|desecrated|augmented|unscalable value)\)", re.I)


def strip_markup(line: str) -> str:
    """'[Warcry|Warcries]' -> 'Warcries', '[Totem]' -> 'Totem': the trade API's keyword links."""
    return MARKUP_PATTERN.sub(lambda m: m.group(2) if m.group(2) is not None else m.group(1), line)


def strip_mod_tags(line: str) -> str:
    """Remove the '(implicit)', '(augmented)' ... markers the game adds to copied item text."""
    return TAG_PATTERN.sub("", strip_markup(line)).strip()


def mod_template(line: str) -> str:
    """'+12% to Fire Resistance' -> '+#% to fire resistance', the shape the trade site uses."""
    return NUMBER_PATTERN.sub("#", strip_mod_tags(line)).lower().strip()


def mod_value(line: str) -> float:
    """The value of a modifier: its number, or the average of a range such as 'Adds 3 to 5'."""
    numbers = [float(n) for n in NUMBER_PATTERN.findall(strip_mod_tags(line))]
    if not numbers:
        return 0.0
    lowered = line.lower()
    if len(numbers) >= 2 and re.search(r"\d\s+to\s+\d", lowered):
        return round((numbers[0] + numbers[1]) / 2, 2)
    return numbers[0]
