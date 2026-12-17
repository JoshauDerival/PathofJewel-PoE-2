from app.services.item_parser_service import item_parser_service
from app.services.text_utils import mod_template, mod_value


def test_parses_rare_jewel(rare_ruby_text):
    jewel = item_parser_service.parse_jewel_text(rare_ruby_text)

    assert jewel.base_type == "Ruby"
    assert jewel.name == "Grim Bane"
    assert jewel.rarity == "rare"
    assert jewel.item_level == 82
    assert [a.value for a in jewel.attributes] == [7, 14, 10]
    assert jewel.attributes[0].id == "explicit.maximum_life"


def test_parses_magic_jewel_base_from_affixed_name():
    text = """Item Class: Jewels
Rarity: Magic
Hale Sapphire of Haste
--------
Item Level: 75
--------
5% increased Attack Speed
"""
    jewel = item_parser_service.parse_jewel_text(text)

    assert jewel.base_type == "Sapphire"
    assert jewel.rarity == "magic"
    assert len(jewel.attributes) == 1
    assert jewel.attributes[0].id == "explicit.attack_speed"


def test_parses_hand_typed_text_without_header():
    text = "Emerald\nItem Level: 80\n+12% to Fire Resistance\n8% increased Cast Speed"
    jewel = item_parser_service.parse_jewel_text(text)

    assert jewel.base_type == "Emerald"
    assert jewel.item_level == 80
    assert [a.id for a in jewel.attributes] == ["explicit.resistance", "explicit.cast_speed"]


def test_skips_metadata_and_marks_implicit():
    text = """Rarity: Rare
Doom Spark
Time-Lost Diamond
--------
Requires: Level 60
Radius: Medium
Item Level: 84
--------
10% increased Critical Damage Bonus (implicit)
--------
Corrupted
"""
    jewel = item_parser_service.parse_jewel_text(text)

    assert jewel.base_type == "Time-Lost Diamond"
    assert len(jewel.attributes) == 1
    assert jewel.attributes[0].type == "implicit"
    assert jewel.attributes[0].name == "10% increased Critical Damage Bonus"


def test_empty_text_gives_unknown_jewel():
    jewel = item_parser_service.parse_jewel_text("")
    assert jewel.base_type == "Unknown Jewel"
    assert jewel.attributes == []


def test_mod_helpers():
    assert mod_template("+12% to Fire Resistance (augmented)") == "+#% to fire resistance"
    assert mod_template("17% increased Damage with [Warcry|Warcries]") == "#% increased damage with warcries"
    assert mod_value("Adds 3 to 5 Fire damage to Attacks") == 4
    assert mod_value("1.5% of Damage Leeched as Life") == 1.5
