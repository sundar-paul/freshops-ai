# Replenishment & Ordering SOP

**Document ID:** SOP-REP-002 | **Version:** 4.0 | **Effective:** February 2025

## Order Calculation Formula

```
Order Qty = (Forecast Daily Sales x Days Until Delivery) + Safety Stock - Current Stock
```

- **Forecast Daily Sales** = 7-day average x day-of-week multiplier x weather multiplier
- **Safety Stock** = Standard deviation x 1.5

## Day-of-Week Multipliers

| Day | Multiplier |
|---|---|
| Monday | 0.85 |
| Tuesday | 0.90 |
| Wednesday | 0.95 |
| Thursday | 1.00 |
| Friday | 1.20 |
| Saturday | 1.45 |
| Sunday | 1.15 |

## Ordering Schedule

| Department | Cut-Off | Delivery | Days |
|---|---|---|---|
| Fruit & Veg | 14:00 day before | 05:00-07:00 | Daily |
| Bakery (pre-packed) | 12:00 two days before | 06:00-08:00 | Mon/Wed/Fri/Sat |
| Bakery (in-store) | 16:00 day before | 04:00-05:00 | Daily |
| Deli & Food-to-Go | 14:00 day before | 05:00-07:00 | Daily |

## Stock Check Before Ordering

1. Count shelf stock (include promotional displays)
2. Count backroom/chiller stock
3. Note items within 2 days of expiry (don't count as sellable)
4. Record zero-stock gaps
5. Update system before generating order suggestion

## Performance Targets

| Metric | Target |
|---|---|
| Key line availability | >97% |
| Waste % of sales | <3.5% |
| Order accuracy vs suggestion | ±15% |
| Backroom stock % | <20% |
