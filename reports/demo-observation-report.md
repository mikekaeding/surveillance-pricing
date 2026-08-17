# Surveillance Pricing Report

Observations analyzed: 1440

## Best Observed Prices

| Subject | Count | Best | Worst | Spread | Average | Best Scenario |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Demo Party Grocery Basket | 150 | USD 188.23 | USD 216.45 | USD 28.22 | USD 205.72 | marketplace_web / zip_60601 / logged_out / desktop / pickup / none |
| Demo Quick Grocery Basket | 150 | USD 45.78 | USD 65.66 | USD 19.88 | USD 56.75 | marketplace_web / zip_60601 / logged_out / desktop / pickup / none |
| Demo Weekly Grocery Basket | 150 | USD 128.82 | USD 153.70 | USD 24.88 | USD 143.47 | marketplace_web / zip_60601 / logged_out / desktop / pickup / none |
| Demo Airport Hotel Room | 150 | USD 168.68 | USD 203.92 | USD 35.24 | USD 186.35 | direct_web / official_location_selector / logged_in / mobile_web / hotel_stay / hotel_loyalty |
| Demo Midtown Hotel Room | 150 | USD 240.32 | USD 276.12 | USD 35.80 | USD 259.37 | direct_web / official_location_selector / logged_in / mobile_web / hotel_stay / hotel_loyalty |
| Demo Riverfront Hotel Room | 150 | USD 203.51 | USD 239.22 | USD 35.71 | USD 222.26 | direct_web / official_location_selector / logged_in / mobile_web / hotel_stay / hotel_loyalty |
| Demo Restaurant Burger Basket | 180 | USD 30.48 | USD 48.84 | USD 18.36 | USD 41.28 | restaurant_direct_web / official_store_selector / logged_out / desktop / pickup / none |
| Demo Restaurant Family Basket | 180 | USD 78.39 | USD 115.09 | USD 36.70 | USD 101.14 | restaurant_direct_web / official_store_selector / logged_out / desktop / pickup / none |
| Demo Restaurant Salad Basket | 180 | USD 26.13 | USD 42.78 | USD 16.65 | USD 35.79 | restaurant_direct_web / official_store_selector / logged_out / desktop / pickup / none |

## Scenario Effects

| Axis | Value | Count | Average | Low | High |
| --- | --- | ---: | ---: | ---: | ---: |
| account_state | logged_in | 360 | USD 155.23 | USD 35.58 | USD 256.45 |
| account_state | logged_out | 1080 | USD 127.12 | USD 26.13 | USD 276.12 |
| channel | aggregator_web | 360 | USD 63.31 | USD 31.49 | USD 115.09 |
| channel | direct_web | 360 | USD 221.92 | USD 168.68 | USD 276.12 |
| channel | marketplace_web | 450 | USD 135.32 | USD 45.78 | USD 216.45 |
| channel | ota_web | 90 | USD 225.60 | USD 182.29 | USD 268.74 |
| channel | restaurant_direct_web | 180 | USD 51.60 | USD 26.13 | USD 96.72 |
| device_profile | desktop | 1080 | USD 125.13 | USD 26.13 | USD 276.12 |
| device_profile | mobile_web | 360 | USD 161.20 | USD 40.55 | USD 270.84 |
| fulfillment | delivery | 720 | USD 101.16 | USD 34.33 | USD 216.45 |
| fulfillment | hotel_stay | 450 | USD 222.66 | USD 168.68 | USD 276.12 |
| fulfillment | pickup | 270 | USD 74.59 | USD 26.13 | USD 191.87 |
| location_label | official_delivery_address | 450 | USD 62.09 | USD 31.49 | USD 115.09 |
| location_label | official_location_selector | 450 | USD 222.66 | USD 168.68 | USD 276.12 |
| location_label | official_store_selector | 90 | USD 45.96 | USD 26.13 | USD 80.33 |
| location_label | zip_60601 | 360 | USD 133.36 | USD 45.78 | USD 211.72 |
| location_label | zip_60607 | 90 | USD 143.14 | USD 62.09 | USD 216.45 |
| membership_state | delivery_membership | 90 | USD 62.69 | USD 35.58 | USD 109.89 |
| membership_state | hotel_loyalty | 180 | USD 212.38 | USD 168.68 | USD 256.45 |
| membership_state | membership | 90 | USD 133.47 | USD 52.03 | USD 206.50 |
| membership_state | none | 1080 | USD 127.12 | USD 26.13 | USD 276.12 |

## Controlled Principles

| Confidence | Segment | Axis | Lower Value | Higher Value | Mean Advantage | Subjects | Observations | Agreement |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| strong | grocery_delivery | fulfillment | pickup | delivery | USD 15.90 | 3 | 180 | 100% |
| strong | restaurant_delivery | fulfillment | pickup | delivery | USD 12.73 | 3 | 180 | 100% |
| strong | restaurant_delivery | channel | restaurant_direct_web | aggregator_web | USD 10.51 | 3 | 180 | 100% |
| strong | hotel | channel | ota_web | direct_web | USD 8.16 | 3 | 180 | 100% |
| strong | hotel | device_profile | mobile_web | desktop | USD 5.32 | 3 | 360 | 100% |
| strong | grocery_delivery | location_label | zip_60601 | zip_60607 | USD 4.45 | 3 | 180 | 100% |

## Observational Principles

| Confidence | Segment | Axis | Lower Value | Higher Value | Mean Advantage | Subjects | Observations | Agreement | Co-Varied Axes |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| strong | hotel | account_state | logged_in | logged_out | USD 17.14 | 3 | 450 | 100% | channel, membership_state |
| strong | hotel | membership_state | hotel_loyalty | none | USD 17.14 | 3 | 450 | 100% | account_state, channel |
| strong | restaurant_delivery | location_label | official_store_selector | official_delivery_address | USD 16.14 | 3 | 540 | 100% | account_state, channel, device_profile, fulfillment, membership_state |
| strong | grocery_delivery | fulfillment | pickup | delivery | USD 15.67 | 3 | 450 | 100% | account_state, device_profile, location_label, membership_state |
| strong | restaurant_delivery | fulfillment | pickup | delivery | USD 13.37 | 3 | 540 | 100% | account_state, device_profile, location_label, membership_state |
| strong | restaurant_delivery | channel | restaurant_direct_web | aggregator_web | USD 11.71 | 3 | 540 | 100% | account_state, device_profile, location_label, membership_state |
| strong | restaurant_delivery | device_profile | desktop | mobile_web | USD 10.04 | 3 | 540 | 100% | account_state, channel, fulfillment, location_label, membership_state |
| strong | grocery_delivery | location_label | zip_60601 | zip_60607 | USD 9.78 | 3 | 450 | 100% | account_state, device_profile, fulfillment, membership_state |
| strong | hotel | device_profile | mobile_web | desktop | USD 5.67 | 3 | 450 | 100% | channel |
| strong | grocery_delivery | device_profile | desktop | mobile_web | USD 3.99 | 3 | 450 | 100% | account_state, fulfillment, location_label, membership_state |
| strong | restaurant_delivery | account_state | logged_out | logged_in | USD 3.94 | 3 | 540 | 100% | channel, device_profile, fulfillment, location_label, membership_state |
| strong | restaurant_delivery | membership_state | none | delivery_membership | USD 3.94 | 3 | 540 | 100% | account_state, channel, device_profile, fulfillment, location_label |
| strong | hotel | channel | direct_web | ota_web | USD 3.68 | 3 | 450 | 100% | account_state, device_profile, membership_state |
| strong | grocery_delivery | account_state | logged_in | logged_out | USD 2.31 | 3 | 450 | 100% | device_profile, fulfillment, location_label, membership_state |
| strong | grocery_delivery | membership_state | membership | none | USD 2.31 | 3 | 450 | 100% | account_state, device_profile, fulfillment, location_label |

## Fee Inversions

| Subject | Lowest Subtotal Path | Lowest Total Path | Subtotal Advantage | Final-Total Penalty |
| --- | --- | --- | ---: | ---: |
| Demo Airport Hotel Room | ota_web / official_location_selector / logged_out / desktop / hotel_stay / none | direct_web / official_location_selector / logged_in / mobile_web / hotel_stay / hotel_loyalty | USD 9.27 | USD 13.61 |
| Demo Midtown Hotel Room | ota_web / official_location_selector / logged_out / desktop / hotel_stay / none | direct_web / official_location_selector / logged_in / mobile_web / hotel_stay / hotel_loyalty | USD 7.79 | USD 17.82 |
| Demo Riverfront Hotel Room | ota_web / official_location_selector / logged_out / desktop / hotel_stay / none | direct_web / official_location_selector / logged_in / mobile_web / hotel_stay / hotel_loyalty | USD 8.45 | USD 15.78 |
| Demo Restaurant Burger Basket | restaurant_direct_web / official_delivery_address / logged_out / desktop / delivery / none | restaurant_direct_web / official_store_selector / logged_out / desktop / pickup / none | USD 0.02 | USD 8.95 |
| Demo Restaurant Salad Basket | restaurant_direct_web / official_delivery_address / logged_out / desktop / delivery / none | restaurant_direct_web / official_store_selector / logged_out / desktop / pickup / none | USD 0.09 | USD 8.20 |

## Interpretation Notes

- Treat one-off differences as leads, not proof.
- Re-run promising scenarios across multiple days before drawing conclusions.
- Compare final totals, because fees and taxes can reverse a cheaper listing price.
- Treat axis advantages as observational unless other scenario axes were held constant.
- Keep screenshots or HTML snapshots for every claim you expect to rely on later.
