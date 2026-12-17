from app.models.jewel import JewelRequest
from app.services.currency_service import currency_service
from app.services.price_estimator_service import MIN_SIMILARITY, price_estimator_service
from app.services.similarity_service import similarity_service
from app.services.stat_mapper_service import stat_mapper_service
from app.services.trade_provider_service import trade_provider_service
from app.services.trade_service import trade_service

MATCHES_SHOWN = 10


class PricingService:
    """The whole pipeline: score the mods, find comparable listings, price from them, explain."""

    def build_query(self, jewel: JewelRequest) -> dict:
        return trade_service.build_search(jewel)

    def estimate_price(self, jewel: JewelRequest) -> dict:
        search = self.build_query(jewel)

        total_score = 0.0
        matched_stats = []
        unmatched_stats = []
        target = []

        for attribute in jewel.attributes:
            mapped_stat = stat_mapper_service.map_stat(attribute.name)

            stat_score = attribute.value * mapped_stat["weight"]
            total_score += stat_score

            stat_info = {
                "name": attribute.name,
                "value": attribute.value,
                "matched": mapped_stat["matched"],
                "trade_stat_id": attribute.id or mapped_stat["trade_stat_id"],
                "weight": mapped_stat["weight"],
                "score": round(stat_score, 2),
            }

            if mapped_stat["matched"] or attribute.id:
                matched_stats.append(stat_info)
            else:
                unmatched_stats.append(stat_info)

            if attribute.id:
                target.append({"id": attribute.id, "value": attribute.value, "weight": mapped_stat["weight"]})

        listings = trade_provider_service.search(search) if target else []

        matches = []
        for listing in listings:
            amount = listing["price"]["amount"]
            currency = currency_service.normalize(listing["price"]["currency"])
            matches.append(
                {
                    "id": listing.get("id", ""),
                    "price": amount,
                    "currency": currency,
                    "price_exalted": currency_service.to_exalted(amount, currency),
                    "similarity": round(similarity_service.compare_listing(target, listing), 2),
                    "seller": (listing.get("seller") or {}).get("name"),
                    "item_level": listing.get("item_level"),
                    "mods": listing.get("mods", []),
                    "outlier": False,
                }
            )

        matches.sort(key=lambda m: (-m["similarity"], m["price_exalted"] if m["price_exalted"] is not None else float("inf")))

        estimate = price_estimator_service.estimate(matches)

        return {
            "estimate": estimate,
            "matches": matches[:MATCHES_SHOWN],
            "analysis": {
                "matched_stats": matched_stats,
                "unmatched_stats": unmatched_stats,
                "total_score": round(total_score, 2),
                "reasons": self.explain(jewel, target, matches, estimate),
            },
            "debug": {
                "trade_query": search,
                "similarity_ready": bool(target),
                "provider": trade_provider_service.name,
                "listings_considered": len(listings),
            },
            "note": self.note(),
        }

    def explain(self, jewel: JewelRequest, target: list[dict], matches: list[dict], estimate: dict) -> list[str]:
        reasons = []

        if not jewel.attributes:
            return ["No modifiers were found on the jewel, so there is nothing to compare."]

        if not target:
            return ["None of the jewel's modifiers could be matched to a trade stat, so no listings were searched."]

        unresolved = len(jewel.attributes) - len(target)
        if unresolved:
            reasons.append(f"{unresolved} modifier(s) could not be matched to a trade stat and were ignored.")

        if not matches:
            reasons.append("The trade search returned no listings for these modifiers.")
            return reasons

        strong = [m for m in matches if m["similarity"] >= MIN_SIMILARITY]
        share = int(MIN_SIMILARITY * 100)
        reasons.append(f"Found {len(matches)} listing(s); {len(strong)} share at least {share}% of the jewel's weighted mods.")

        if not strong:
            reasons.append("No close matches, so the price comes from the nearest listings and confidence is reduced.")

        unknown_currency = [m for m in matches if m["price_exalted"] is None]
        if unknown_currency:
            reasons.append(
                f"{len(unknown_currency)} listing(s) were priced in a currency with no known exchange rate and were skipped."
            )

        if estimate.get("outliers_removed"):
            reasons.append(f"Removed {estimate['outliers_removed']} price outlier(s) far from the rest.")

        if estimate.get("price") is not None:
            reasons.append(
                f"Typical price is {estimate['price']} ex "
                f"(similarity-weighted median of {estimate['listing_count']} listing(s)); "
                f"list at about {estimate['recommended_price']} ex to sell quickly."
            )

        return reasons

    def note(self) -> str:
        if trade_provider_service.name == "mock":
            return "Estimate is based on sample listings (TRADE_PROVIDER=mock). Set TRADE_PROVIDER=poe for live trade data."
        return "Estimate is based on live listings from the official Path of Exile 2 trade site. Currency rates are approximate."


pricing_service = PricingService()
