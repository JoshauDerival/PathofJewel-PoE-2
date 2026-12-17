# How pricing works

1. **Parse.** The copied item text is split on `--------`. The header gives rarity, name and base type; every line with a number that is not metadata (`Item Level`, `Requires`, `Radius`, …) is a modifier. Tags like `(implicit)` and `(augmented)` are stripped; the mod's value is its number, or the average of a range (`Adds 3 to 5` → 4).
2. **Map.** Each mod gets a stat id (see [architecture](architecture.md#stat-ids)) and a weight from `stat_mapping.json`. Mods without a stat id cannot be searched and are listed under `unmatched_stats`.
3. **Search.** The trade query asks for the same base type and rarity, with each mod at **80% or more** of our roll, so slightly worse jewels count as comparable. With 3 or more mods, listings need all but one of them (`count` group). Results are sorted cheapest first; the first `POE_FETCH_LIMIT` (default 20) are fetched.
4. **Convert.** Prices are converted to Exalted Orbs with `data/currency_rates.json`. Listings in a currency with no rate are skipped.
5. **Score similarity** (0–1). For each of our mods present on the listing, add its weight × roll closeness (1.0 for the same roll, down to 0.5 when far apart); divide by the total weight. Each extra mod on the listing that we lack lowers the score a little.
6. **Pick comparables.** Up to 10 listings with similarity ≥ 0.5. If there are none, the 5 nearest are used and confidence is halved.
7. **Remove outliers.** Prices outside Tukey's fences (1.5 × IQR beyond the quartiles) are dropped; with fewer than 4 listings, prices more than 4× from the median are dropped. Outliers stay in `matches` with `"outlier": true`.
8. **Price.** The estimate is the **similarity-weighted median**. The recommended listing price is 95% of it.
9. **Confidence** = 0.35 × listing count (full at 8) + 0.4 × average similarity + 0.25 × price agreement (1 − coefficient of variation). Labels: high ≥ 0.75, medium ≥ 0.5, low otherwise.

## Things to know

- Searching cheapest-first means the estimate leans towards the **market floor**: what the jewel sells for quickly, not what the most optimistic seller asks.
- Currency rates are a static file. Update `data/currency_rates.json` when the market moves.
- Weights in `stat_mapping.json` are hand-tuned guesses. Adjusting them is the easiest way to improve similarity.
