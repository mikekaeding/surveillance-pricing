# Surveillance Pricing Research Report

Date: 2026-07-20

This report summarizes a research sprint on how to minimize consumer prices across hotels, grocery delivery, restaurant delivery, and general retail. It combines primary-source research, empirical studies, and automated experiments run in this repository.

The headline result is blunt: the biggest consumer savings usually do not come from subtle browser/cookie tricks. They come from avoiding fee stacks, comparing legitimate channels, checking final checkout totals, and exploiting ordinary published discounts before payment.

## Executive Summary

The levers that matter most, in ranked order:

| Rank | Lever | Best Domain | Median Savings Estimate | What It Means |
| ---: | --- | --- | ---: | --- |
| 1 | Direct pickup instead of marketplace delivery | Restaurants | `USD 31.53/use`, `USD 2,594.62/year` | Avoids menu markup, service fee, delivery fee, and delivery tip/convenience cost. |
| 2 | Grocery pickup instead of marketplace delivery | Grocery | `USD 20.82/use`, `USD 1,272.62/year` | Avoids most grocery delivery and service fees while keeping online basket building. |
| 3 | Direct restaurant delivery instead of marketplace delivery | Restaurants | `USD 13.94/use`, `USD 806.40/year` | Keeps delivery but reduces marketplace markup and platform fee load. |
| 4 | Coupons, cashback, and basket-threshold offers | Retail/grocery/hotels | `USD 13.85/use`, `USD 361.95/year` | Boring, repeatable, and often larger than session-personalization effects. |
| 5 | Compare hotel direct/member/mobile/OTA final totals | Hotels | `USD 71.16/trip`, `USD 316.86/year` | Channel shopping matters, but the winner changes by trip. |
| 6 | Compare legitimate Instacart price groups | Grocery | `USD 4.87/order`, `USD 293.75/year` | Documented same-cart same-store price variation can matter at household scale. |
| 7 | Hotel member rate and points check | Hotels | `USD 62.55/trip`, `USD 279.55/year` | Free loyalty programs often beat public direct rates, especially after point value. |
| 8 | Clean logged-out session check | Cross-market | `USD 1.77/use`, `USD 64.08/year` | Worth testing, but much lower expected value and less reliable than fee/channel levers. |

The practical buying strategy is:

1. Compare final totals, not listed prices.
2. For restaurants, check direct pickup first, direct delivery second, marketplace delivery last.
3. For grocery delivery, check pickup and store-direct options before Instacart-style delivery.
4. For hotels, check direct public, direct member, direct mobile/app, and two or three OTAs.
5. For Instacart, treat same-cart price variation as real enough to test, but do not confuse it with delivery/service fee savings.
6. Use clean-session checks as a low-cost diagnostic, not as the main money-saving strategy.

## What I Researched

Primary and empirical sources used:

- FTC surveillance-pricing materials: the FTC reports that precise location, browser history, shopping history, cart behavior, time, channel, and other consumer data can feed individualized pricing systems. Source: https://www.ftc.gov/news-events/news/press-releases/2025/01/ftc-surveillance-pricing-study-indicates-wide-range-personal-data-used-set-individualized-consumer
- FTC surveillance-pricing resource page: collects the 6(b) study orders, research summaries, issue spotlight, and RFI. Source: https://www.ftc.gov/news-events/features/surveillance-pricing
- Consumer Reports / Groundwork / More Perfect Union Instacart investigation: over 400 shoppers, four U.S. cities, same-store same-time tests. They report that 74% of tested items varied, average low-to-high item spread was 13%, max spread was 23%, basket totals varied about 7%, and the average family-of-four swing could be about `USD 1,200/year`. Sources: https://www.consumerreports.org/media-room/press-releases/2025/12/new-report-exposes-instacarts-hidden-price-games/ and https://groundworkcollaborative.org/work/instacart/
- Consumer Reports food-delivery fee report: across seven cities, DoorDash had the highest average proportion of additional consumer fees among tested apps; the report also documents fee/tip stacks becoming very large relative to food plus taxes. Source: https://innovation.consumerreports.org/Food-delivery_-Report.pdf
- DoorDash merchant pricing explainer: confirms marketplace delivery/pickup commissions exist and vary by plan; online ordering can have different economics, including 0% commission plus processing for some products. Source: https://merchants.doordash.com/en-us/learning-center/delivery-commission
- European Commission 2018 personalized pricing/ranking mystery-shopping study: stronger evidence for personalized ranking than consistent same-product personalized pricing; price differences occurred in 6% of identical-product situations, median difference under 1.6%. Source: https://commission.europa.eu/publications/consumer-market-study-online-market-segmentation-through-personalised-pricingoffers-european-union_en
- OECD personalized-pricing paper: distinguishes personalized pricing from ordinary dynamic/yield pricing. Source: https://www.oecd.org/en/publications/personalised-pricing-in-the-digital-era_db4d9c9c-en.html
- Northeastern/IMC price discrimination and steering study: found evidence of price steering and discrimination on several retail and travel sites, with travel showing more inconsistencies than controls. Source: https://personalization.ccs.neu.edu/static/pdf/imc151-hannak.pdf
- Hotel channel research: one OTA/direct analysis found an average `USD 18.43/night` hotel saving via OTAs, but it excluded chain loyalty and OTA loyalty offers. Source: https://www.self.inc/info/cost-analysis-online-travel-agencies-vs-direct/
- Hotel loyalty/member sources: Hilton states member discount rates vary by circumstances and can start from 2%; major hotel chains publish member-rate benefits. Sources: https://www.hilton.com/en/hilton-honors/terms/ and https://www.marriott.com/loyalty.mi and https://www.ihg.com/content/us/en/deals/member-offers/memberrate

## Experiments Run

I ran two automated experiment families.

### 1. Monte Carlo Lever Sweeps

Command:

```sh
PYTHONPATH=src python3 -m surveillance_pricing run-sweeps --iterations 50000 --seed 20260720 --output reports/lever-sweep-results.md
```

Output artifact: `reports/lever-sweep-results.md`

This ran 50,000 randomized trials per lever. Each lever used source-informed ranges for basket/order size, frequency, fee rates, markup rates, discount rates, and channel differences.

Stability check: I re-ran the sweep over ten additional seeds with 10,000 iterations each. Median annual savings remained stable:

| Lever | Min Median Annual | Avg Median Annual | Max Median Annual |
| --- | ---: | ---: | ---: |
| `restaurant_direct_pickup` | `USD 2,566.20` | `USD 2,590.45` | `USD 2,604.46` |
| `grocery_pickup` | `USD 1,252.80` | `USD 1,265.56` | `USD 1,273.14` |
| `restaurant_direct_delivery` | `USD 799.59` | `USD 804.14` | `USD 810.37` |
| `cashback_coupon_stack` | `USD 352.22` | `USD 360.64` | `USD 373.10` |
| `hotel_channel_shop` | `USD 311.62` | `USD 314.74` | `USD 319.66` |
| `instacart_price_group` | `USD 287.44` | `USD 294.21` | `USD 297.42` |
| `hotel_member_rate` | `USD 271.25` | `USD 276.63` | `USD 283.36` |
| `clean_session_check` | `USD 58.88` | `USD 63.49` | `USD 65.88` |

### 2. Matched Scenario Demo Observations

Command:

```sh
PYTHONPATH=src python3 -m surveillance_pricing seed-demo --db reports/demo-observations.sqlite3 --days 30 --seed 20260720
PYTHONPATH=src python3 -m surveillance_pricing analyze --db reports/demo-observations.sqlite3 --output reports/demo-observation-report.md
```

Output artifact: `reports/demo-observation-report.md`

This generated 1,440 synthetic observations: 9 subjects, 16 scenarios, 30 simulated days. It includes matched scenario pairs so the analyzer can distinguish controlled findings from confounded observational findings.

Controlled findings from the 30-day demo:

| Segment | Controlled Lever | Mean Advantage |
| --- | --- | ---: |
| Grocery delivery | Pickup beat delivery | `USD 15.90/use` |
| Restaurant delivery | Pickup beat delivery | `USD 12.73/use` |
| Restaurant delivery | Direct delivery beat aggregator delivery | `USD 10.51/use` |
| Hotel | OTA beat non-member direct | `USD 8.16/use` |
| Hotel | Mobile web beat desktop | `USD 5.32/use` |
| Grocery delivery | ZIP 60601 beat ZIP 60607 | `USD 4.45/use` |

The demo also found fee inversions: lower hotel subtotals on OTA paths sometimes lost once final fees were included. In the synthetic report, OTA had lower subtotals but lost final-total comparisons by about `USD 13.61` to `USD 17.82`.

## Lever Analysis

### Restaurant Delivery

Most important lever: avoid marketplace delivery when you can.

The savings stack is usually:

- restaurant menu markup on marketplace apps
- service fee
- delivery fee
- regulatory/local fee in some cities
- delivery tip
- small-order fee or priority fee
- lost restaurant-direct coupons or loyalty offers

The Monte Carlo sweep estimated:

| Lever | Median Per Use | Annual Median | Annual P10 | Annual P90 |
| --- | ---: | ---: | ---: | ---: |
| Direct pickup instead of marketplace delivery | `USD 31.53` | `USD 2,594.62` | `USD 1,052.46` | `USD 5,149.17` |
| Direct delivery instead of marketplace delivery | `USD 13.94` | `USD 806.40` | `USD 312.72` | `USD 1,699.44` |

Interpretation:

- If you are willing to pick up, this is the largest single lever in the whole study.
- If you still want delivery, direct restaurant delivery can still save meaningful money.
- Marketplace membership can help, but it usually attacks only part of the fee stack. It does not necessarily remove menu markup.

Recommended test:

1. Build the same basket on DoorDash or another marketplace.
2. Build the same basket on the restaurant's own site.
3. Compare pickup and delivery separately.
4. Record food subtotal, delivery fee, service fee, taxes, tip, discount, and final total.

Best practical rule:

> For restaurants, direct pickup is the default cheapest path. Direct delivery is the next best path. Marketplace delivery should be treated as the premium convenience option.

### Grocery Delivery / Instacart

There are two different grocery problems:

1. Delivery fee/service fee/fulfillment markup.
2. Same-store same-time personalized or experimental item pricing.

They should not be mixed together. The first is usually larger and easier to control. The second is more disturbing from a surveillance-pricing standpoint.

The Monte Carlo sweep estimated:

| Lever | Median Per Use | Annual Median | Annual P10 | Annual P90 |
| --- | ---: | ---: | ---: | ---: |
| Grocery pickup instead of marketplace delivery | `USD 20.82` | `USD 1,272.62` | `USD 594.00` | `USD 2,430.72` |
| Compare legitimate household/consenting shopper price groups | `USD 4.87` | `USD 293.75` | `USD 94.08` | `USD 774.20` |

The external Instacart investigation is stronger than the model here: it found basket totals varying about 7% on identical carts and estimated a possible `USD 1,200/year` household swing for a family of four.

Interpretation:

- Pickup vs delivery is the first grocery lever to test because fees are reliable and visible.
- Same-cart Instacart variation is real enough to measure carefully.
- The same-cart lever may be larger for heavy grocery-delivery households than for occasional users.

Recommended test:

1. Pick 3 fixed baskets: quick basket, weekly basket, party/heavy basket.
2. Test the same store, same time, same ZIP/address selector.
3. Compare delivery vs pickup.
4. Compare logged-out, logged-in, membership, and consenting household accounts.
5. Capture item-level prices and final checkout totals separately.

Best practical rule:

> Grocery pickup beats grocery delivery on reliability. Same-cart price variation is the surveillance-pricing issue to document, but delivery/service fees are the savings lever most consumers can use immediately.

### Hotels

Hotels are different. The dominant mechanism is not always hidden personalization. It is channel competition plus loyalty pricing plus final-fee presentation.

The Monte Carlo sweep estimated:

| Lever | Median Per Trip | Annual Median | Annual P10 | Annual P90 |
| --- | ---: | ---: | ---: | ---: |
| Compare direct/member/mobile/OTA final totals | `USD 71.16` | `USD 316.86` | `USD 78.96` | `USD 962.72` |
| Check free hotel loyalty/member rate | `USD 62.55` | `USD 279.55` | `USD 59.43` | `USD 899.64` |

External evidence is mixed:

- One OTA/direct analysis found `USD 18.43/night` average savings through OTAs across 90 hotel quotes, with larger savings for some OTAs, but excluded hotel loyalty and OTA loyalty offers.
- Major hotel chains publish member-rate benefits. Hilton terms say member discounts can vary from 2% depending on circumstances; other chains advertise member rates and exclusive offers.
- The demo found a useful contradiction: OTA beat non-member direct in a matched channel test, but direct loyalty/mobile won overall after fees and discounts.

Interpretation:

- Do not be loyal to either direct or OTA as a rule.
- Compare final totals across direct public, direct member, direct mobile/app, and at least two OTAs.
- Value points, Wi-Fi, breakfast, resort-fee handling, cancellation rules, and customer-service risk separately.

Recommended hotel test matrix:

| Axis | Values |
| --- | --- |
| Channel | direct, OTA 1, OTA 2 |
| Account | logged out, free member |
| Device | desktop, mobile web/app |
| Rate type | refundable, nonrefundable |
| Stay shape | 1 night, 2 nights, 3+ nights |

Best practical rule:

> For hotels, the cheapest path is situational. Always compare direct member/mobile against OTA final totals, and never trust the subtotal.

### General Retail

For ordinary retail, the biggest reliable levers are often not surveillance-specific:

- coupon codes
- cashback portals
- loyalty offers
- card-linked offers
- basket thresholds
- competitor price matching
- sale timing
- open-box/refurbished paths

The Monte Carlo sweep estimated:

| Lever | Median Per Use | Annual Median | Annual P10 | Annual P90 |
| --- | ---: | ---: | ---: | ---: |
| Coupon/cashback/basket-threshold stack | `USD 13.85` | `USD 361.95` | `USD 74.58` | `USD 1,261.50` |
| Clean logged-out session check | `USD 1.77` | `USD 64.08` | `USD 0.00` | `USD 474.50` |

Interpretation:

- Coupon/cashback checks are higher expected value than clean-session checks.
- Clean sessions are still useful for research, especially to detect ranking changes, promotions, or logged-in penalties.
- Personalized ranking may matter more often than literal same-SKU personalized pricing.

Recommended test:

1. Track final total for a fixed SKU.
2. Track result ranking separately from price.
3. Compare logged-in vs logged-out.
4. Compare direct store vs marketplace.
5. Add coupons and cashback only after recording the pre-discount total.

Best practical rule:

> For retail, price tracking plus coupon/cashback beats trying to outguess the personalization system most of the time.

## Which Levers Are Most Worth Automating?

High-value automation:

1. Final-total capture for restaurant direct vs marketplace.
2. Grocery pickup vs delivery basket comparison.
3. Hotel direct/member/mobile/OTA comparison.
4. Instacart-style item-level same-cart comparison across consenting accounts or locations.
5. Coupon/cashback candidate tracking.

Medium-value automation:

1. Clean-session vs normal-session checks.
2. Device profile checks.
3. Ranking-position capture.
4. Cart-age tests.

Low-value or risky/low-quality automation:

1. Trying to bypass anti-bot systems.
2. Trying to spoof device/location attestation.
3. Over-sampling one retailer until results are noisy or blocked.
4. Treating one-off differences as proof.

## Recommended Research Protocol

Use matched pairs whenever possible.

Bad comparison:

- logged-in mobile member pickup in ZIP A vs logged-out desktop delivery in ZIP B

Good comparison:

- same account state, same device, same ZIP, same channel, same basket, pickup vs delivery only

Every observation should store:

- subject
- scenario
- timestamp
- item subtotal
- fees
- taxes
- discounts
- final total
- availability
- rank/order if search results are involved
- screenshot or HTML snapshot hash
- source URL
- notes about cancellation/refundability/perks

Minimum viable live experiment:

| Domain | Subjects | Scenarios | Repeats |
| --- | ---: | ---: | ---: |
| Restaurants | 10 baskets | marketplace delivery, marketplace pickup, direct delivery, direct pickup | 7 days |
| Grocery | 6 baskets | pickup, delivery, member, non-member, ZIP/store variants | 7 days |
| Hotels | 20 stays | direct public, direct member, mobile/app, OTA 1, OTA 2 | 3 date windows |
| Retail | 20 SKUs | logged-in, logged-out, clean session, coupon/cashback | 7 days |

The first live goal should be about 1,000 observations. That is enough to see which levers are obviously large before investing in more automation.

## How Much Can Be Saved?

For a heavy convenience-app household, plausible annual savings are large:

| Pattern | Main Changes | Plausible Annual Savings |
| --- | --- | ---: |
| Frequent restaurant delivery user | Switch half of marketplace delivery to direct pickup/direct delivery | `USD 800` to `USD 2,500+` |
| Heavy grocery delivery household | Switch many orders to pickup and compare price groups | `USD 900` to `USD 2,000+` |
| Moderate hotel traveler | Compare member/mobile/direct/OTA final totals | `USD 250` to `USD 900` |
| General online shopper | Coupon/cashback/threshold automation | `USD 100` to `USD 1,000+` |
| Clean-session-only strategy | Compare logged-out and normal sessions | Usually `USD 0` to `USD 500`, lower confidence |

For most people, the highest-impact stack is:

1. Restaurant direct pickup/direct delivery.
2. Grocery pickup/store-direct pickup.
3. Hotel channel/member/mobile comparison.
4. Coupon/cashback/threshold automation.
5. Same-cart price-group testing.
6. Clean session/device/location diagnostics.

## Key Takeaways

The biggest lever is not “incognito mode.” It is refusing the expensive fulfillment path.

Restaurant and grocery delivery apps turn convenience into a layered price stack. That stack is visible enough to beat without needing to defeat anything. The consumer-protection research angle is still important, especially for Instacart-style same-cart price experiments, but the immediate savings usually come from fulfillment/channel choices.

Hotels require more nuance. OTAs can beat direct public rates, but member/mobile direct can beat OTAs after fees, points, and perks. The correct hotel strategy is not “always book direct” or “always use OTAs.” It is “compare final totals across channels every time.”

Clean-session checks are useful as diagnostics. They should stay in the research system, but they are not the main savings engine.

The next live research priority should be a human-minimized collector for final totals across restaurants, grocery baskets, and hotels, with screenshots and hashes for every observation.

