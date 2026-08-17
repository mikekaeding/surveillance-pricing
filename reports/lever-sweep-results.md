# Lever Sweep Results

These results are Monte Carlo estimates, not live retailer measurements.

| Rank | Segment | Lever | Evidence | Win Rate | Median Per Use | Annual P10 | Annual Median | Annual P90 | Notes |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | restaurant_delivery | Order direct pickup instead of marketplace delivery | high | 100% | USD 31.53 | USD 1052.46 | USD 2594.62 | USD 5149.17 | Captures menu markup, service fee, delivery fee, and delivery tip/convenience stack. |
| 2 | grocery_delivery | Use grocery pickup instead of marketplace delivery | high | 100% | USD 20.82 | USD 594.00 | USD 1272.62 | USD 2430.72 | Avoids most delivery fees and service fees while preserving online basket building. |
| 3 | restaurant_delivery | Order direct delivery instead of marketplace delivery | medium | 100% | USD 13.94 | USD 312.72 | USD 806.40 | USD 1699.44 | Keeps delivery convenience while reducing marketplace menu markup and service fees. |
| 4 | retail | Stack coupon, cashback, and basket-threshold offers | medium | 100% | USD 13.85 | USD 74.58 | USD 361.95 | USD 1261.50 | Models ordinary coupon/cashback discovery, not hidden personalized pricing. |
| 5 | hotel | Compare direct, member, mobile, and OTA final totals | medium | 99% | USD 71.16 | USD 78.96 | USD 316.86 | USD 962.72 | Models shopping multiple legitimate channels and picking the lowest final total. |
| 6 | grocery_delivery | Compare legitimate household/consenting shopper price groups before checkout | high | 100% | USD 4.87 | USD 94.08 | USD 293.75 | USD 774.20 | Models documented same-store same-time Instacart basket variation. |
| 7 | hotel | Check free hotel loyalty/member rate before booking | high | 98% | USD 62.55 | USD 59.43 | USD 279.55 | USD 899.64 | Models public member-rate discounts plus rough point value, before elite perks. |
| 8 | cross_market | Compare logged-out clean session against normal logged-in session | low | 74% | USD 1.77 | USD 0.00 | USD 64.08 | USD 474.50 | Models small average effect with occasional larger steering or promotional differences. |
