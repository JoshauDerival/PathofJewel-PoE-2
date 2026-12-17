import re

from app.models.jewel import JewelAttribute, JewelRequest
from app.services.stat_mapper_service import stat_mapper_service
from app.services.text_utils import NUMBER_PATTERN, mod_value, strip_mod_tags

SEPARATOR = "--------"

# Lines in copied item text that describe the item, not its modifiers.
META_PREFIXES = (
    "item class:",
    "rarity:",
    "item level:",
    "requires",
    "requirements:",
    "level:",
    "quality:",
    "radius:",
    "limited to:",
    "note:",
    "stack size:",
    "sockets:",
)
META_LINES = {"corrupted", "unidentified", "mirrored", "split", "unmodifiable", "sanctified"}

KNOWN_JEWEL_BASES = (
    "Timeless Jewel",
    "Time-Lost Ruby",
    "Time-Lost Emerald",
    "Time-Lost Sapphire",
    "Time-Lost Diamond",
    "Ruby",
    "Emerald",
    "Sapphire",
    "Diamond",
)


class ItemParserService:
    """Turns the text Path of Exile 2 copies to the clipboard (Ctrl+C on an item) into a JewelRequest."""

    def parse_jewel_text(self, item_text: str) -> JewelRequest:
        sections = self._split_sections(item_text)

        rarity = None
        name = None
        base_type = "Unknown Jewel"
        item_level = 0
        attributes: list[JewelAttribute] = []

        if sections:
            rarity, name, base_type = self._parse_header(sections[0])

        for section in sections:
            for line in section:
                if line.lower().startswith("item level:"):
                    match = NUMBER_PATTERN.search(line)
                    item_level = int(match.group()) if match else 0
                elif self._looks_like_modifier(line):
                    attributes.append(self._parse_modifier(line))

        if base_type == "Unknown Jewel":
            base_type = self._guess_base(item_text)

        return JewelRequest(
            base_type=base_type,
            item_level=item_level,
            rarity=rarity,
            name=name,
            attributes=attributes,
        )

    def _split_sections(self, item_text: str) -> list[list[str]]:
        sections: list[list[str]] = [[]]
        for raw_line in item_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith(SEPARATOR):
                if sections[-1]:
                    sections.append([])
                continue
            sections[-1].append(line)
        return [section for section in sections if section]

    def _parse_header(self, header: list[str]) -> tuple[str | None, str | None, str]:
        rarity = None
        names: list[str] = []

        for line in header:
            lowered = line.lower()
            if lowered.startswith("rarity:"):
                rarity = line.split(":", 1)[1].strip().lower()
            elif self._is_meta(line) or self._looks_like_modifier(line):
                # Item class, item level, or (in hand-typed text with no separators) mods.
                continue
            else:
                names.append(line)

        if not names:
            return rarity, None, "Unknown Jewel"

        if len(names) >= 2:
            # Rare and unique items: first line is the name, second is the base type.
            return rarity, names[0], names[1]

        # Normal and magic items show one line; for magic it wraps the base in affixes.
        only = names[0]
        return rarity, None, self._base_in(only) or only

    def _looks_like_modifier(self, line: str) -> bool:
        if self._is_meta(line):
            return False
        return bool(NUMBER_PATTERN.search(line))

    def _is_meta(self, line: str) -> bool:
        lowered = line.lower()
        return lowered.startswith(META_PREFIXES) or lowered in META_LINES

    def _parse_modifier(self, line: str) -> JewelAttribute:
        mod_type = "explicit"
        lowered = line.lower()
        if "(implicit)" in lowered:
            mod_type = "implicit"
        elif "(enchant)" in lowered:
            mod_type = "enchant"
        elif "(rune)" in lowered:
            mod_type = "rune"

        clean = strip_mod_tags(line)
        return JewelAttribute(
            id=stat_mapper_service.resolve_trade_id(clean, mod_type),
            name=clean,
            value=mod_value(clean),
            type=mod_type,
        )

    def _base_in(self, text: str) -> str | None:
        for base in KNOWN_JEWEL_BASES:
            if re.search(rf"\b{re.escape(base)}\b", text, re.I):
                return base
        return None

    def _guess_base(self, item_text: str) -> str:
        for line in item_text.splitlines():
            line = line.strip()
            if not line or self._looks_like_modifier(line) or line.lower().startswith("item class:"):
                continue
            base = self._base_in(line)
            if base:
                return base
            if "jewel" in line.lower():
                return line
        return "Unknown Jewel"

    # Kept for backwards compatibility with earlier code.
    def extract_first_number(self, text: str) -> float:
        match = NUMBER_PATTERN.search(text)
        return float(match.group()) if match else 0.0


item_parser_service = ItemParserService()
