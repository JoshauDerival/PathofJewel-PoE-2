from statistics import median, pstdev

# Listings less alike than this are only used when nothing better exists.
MIN_SIMILARITY = 0.5
# How many of the most similar listings to price from.
MAX_COMPARABLES = 10
# Undercut the typical price a little so the jewel actually sells.
UNDERCUT = 0.95


class PriceEstimatorService:
    """Turns comparable listings into a price, a suggested listing price and a confidence score."""

    def estimate(self, matches: list[dict]) -> dict:
        """
        matches: dicts with "price_exalted" (float) and "similarity" (0..1), most similar first.
        Marks outliers in place (match["outlier"] = True). Prices are in Exalted Orbs.
        """
        priced = [m for m in matches if m.get("price_exalted") is not None]
        if not priced:
            return self._empty()

        comparables = [m for m in priced if m["similarity"] >= MIN_SIMILARITY][:MAX_COMPARABLES]
        weak_matches = False
        if not comparables:
            comparables = priced[:5]
            weak_matches = True

        kept, outliers = self.remove_outliers(comparables)
        for match in outliers:
            match["outlier"] = True

        prices = [m["price_exalted"] for m in kept]
        weights = [max(m["similarity"], 0.05) for m in kept]
        typical = self.weighted_median(prices, weights)

        confidence = self.confidence(kept, weak_matches)

        return {
            "price": self._round(typical),
            "currency": "exalted",
            "listing_count": len(kept),
            "average": self._round(sum(prices) / len(prices)),
            "median": self._round(median(prices)),
            "min": self._round(min(prices)),
            "max": self._round(max(prices)),
            "recommended_price": self._round(typical * UNDERCUT),
            "confidence": confidence,
            "confidence_label": self.confidence_label(confidence),
            "outliers_removed": len(outliers),
        }

    def remove_outliers(self, matches: list[dict]) -> tuple[list[dict], list[dict]]:
        """Drop prices far outside the rest (Tukey's fences on the interquartile range)."""
        if len(matches) < 4:
            # Too few listings for quartiles: drop only prices 4x away from the median.
            mid = median(m["price_exalted"] for m in matches)
            kept = [m for m in matches if mid / 4 <= m["price_exalted"] <= mid * 4]
        else:
            prices = sorted(m["price_exalted"] for m in matches)
            q1 = self.percentile(prices, 25)
            q3 = self.percentile(prices, 75)
            spread = q3 - q1
            low, high = q1 - 1.5 * spread, q3 + 1.5 * spread
            kept = [m for m in matches if low <= m["price_exalted"] <= high]

        if not kept:
            return matches, []

        kept_ids = {id(m) for m in kept}
        outliers = [m for m in matches if id(m) not in kept_ids]
        return kept, outliers

    def confidence(self, kept: list[dict], weak_matches: bool) -> float:
        if not kept:
            return 0.0

        prices = [m["price_exalted"] for m in kept]
        count_factor = min(len(kept) / 8, 1.0)
        similarity_factor = sum(m["similarity"] for m in kept) / len(kept)
        mean = sum(prices) / len(prices)
        spread = pstdev(prices) / mean if mean else 1.0
        agreement_factor = 1 - min(spread, 1.0)

        score = 0.35 * count_factor + 0.4 * similarity_factor + 0.25 * agreement_factor
        if weak_matches:
            score *= 0.5
        return round(score, 2)

    @staticmethod
    def confidence_label(confidence: float) -> str:
        if confidence >= 0.75:
            return "high"
        if confidence >= 0.5:
            return "medium"
        if confidence > 0:
            return "low"
        return "none"

    @staticmethod
    def percentile(sorted_values: list[float], percent: float) -> float:
        if len(sorted_values) == 1:
            return sorted_values[0]
        position = (len(sorted_values) - 1) * percent / 100
        lower = int(position)
        upper = min(lower + 1, len(sorted_values) - 1)
        return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * (position - lower)

    @staticmethod
    def weighted_median(values: list[float], weights: list[float]) -> float:
        pairs = sorted(zip(values, weights, strict=True))
        half = sum(weights) / 2
        running = 0.0
        for value, weight in pairs:
            running += weight
            if running >= half:
                return value
        return pairs[-1][0]

    @staticmethod
    def _round(value: float) -> float:
        if value >= 100:
            return round(value)
        if value >= 10:
            return round(value, 1)
        return round(value, 2)

    @staticmethod
    def _empty() -> dict:
        return {
            "price": None,
            "currency": "exalted",
            "listing_count": 0,
            "confidence": 0.0,
            "confidence_label": "none",
            "outliers_removed": 0,
        }


price_estimator_service = PriceEstimatorService()
