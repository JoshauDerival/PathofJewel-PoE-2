from app.models.jewel import JewelRequest

# How hard extra mods on a listing (mods our jewel does not have) pull the similarity down.
EXTRA_MOD_PENALTY = 0.15


class SimilarityService:
    """Scores how alike two jewels are, from 0 (nothing shared) to 1 (same mods, same rolls)."""

    def compare(self, target: JewelRequest, candidate: JewelRequest) -> float:
        target_ids = {attr.id for attr in target.attributes if attr.id}
        candidate_ids = {attr.id for attr in candidate.attributes if attr.id}

        if not target_ids:
            return 0.0

        return round(len(target_ids & candidate_ids) / len(target_ids), 2)

    def compare_listing(self, target: list[dict], listing: dict) -> float:
        """
        target:  [{"id": ..., "value": ..., "weight": ...}] for each mod of our jewel with a stat id
        listing: a normalized listing whose "attributes" are {"id", "value"} dicts (or bare id strings)
        """
        if not target:
            return 0.0

        listing_values: dict[str, float | None] = {}
        for attribute in listing.get("attributes", []):
            if isinstance(attribute, str):
                listing_values[attribute] = None
            else:
                listing_values[attribute["id"]] = attribute.get("value")

        total_weight = sum(mod["weight"] for mod in target) or 1
        score = 0.0

        for mod in target:
            if mod["id"] not in listing_values:
                continue
            score += mod["weight"] * self._roll_closeness(mod.get("value"), listing_values[mod["id"]])

        similarity = score / total_weight

        target_ids = {mod["id"] for mod in target}
        extra_mods = len(set(listing_values) - target_ids)
        similarity *= 1 / (1 + EXTRA_MOD_PENALTY * extra_mods)

        return round(max(0.0, min(1.0, similarity)), 4)

    def _roll_closeness(self, target_value: float | None, listing_value: float | None) -> float:
        """1.0 for the same roll, down to 0.5 when the rolls are far apart."""
        if not target_value or listing_value is None:
            return 1.0
        difference = abs(listing_value - target_value) / abs(target_value)
        return 1.0 - 0.5 * min(1.0, difference)


similarity_service = SimilarityService()
