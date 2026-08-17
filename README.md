# Surveillance Pricing Research Lab

Surveillance Pricing Research Lab is a local, evidence-oriented toolkit for studying consumer-facing price variation across hotels, grocery delivery, restaurant delivery, and retail sites.

The system is designed for repeatable research, not access-control evasion. It helps you define comparable scenarios, randomize collection order, store observations with evidence hashes, and analyze which legitimate purchase paths produce lower prices.

## What It Does

- Tracks subjects such as hotels, grocery baskets, restaurant baskets, and retail items.
- Defines scenario axes such as channel, location, account state, device profile, fulfillment mode, and membership state.
- Randomizes collection tasks to reduce time-of-day bias.
- Stores observations in SQLite with subtotal, fees, taxes, discounts, total, availability, notes, and evidence file hashes.
- Imports and exports observations as CSV.
- Produces Markdown reports showing best observed prices, price spreads, controlled scenario-pair principles, observational principles, and fee inversions.

## Quick Start

The package has no production dependencies. The project targets Python 3.14, while the core code intentionally sticks to conservative syntax so the current scaffold can be tested on older local interpreters.

From a source checkout, run commands with `PYTHONPATH=src`:

```sh
PYTHONPATH=src python3 -m surveillance_pricing init --db price-lab.sqlite3
PYTHONPATH=src python3 -m surveillance_pricing template --kind hotel --output hotel-plan.json
PYTHONPATH=src python3 -m surveillance_pricing load-plan --db price-lab.sqlite3 --plan hotel-plan.json
PYTHONPATH=src python3 -m surveillance_pricing next-runs --db price-lab.sqlite3 --limit 10 --seed 20260720
```

To exercise the analyzer without waiting for real collection, seed a deterministic demo dataset:

```sh
PYTHONPATH=src python3 -m surveillance_pricing seed-demo --db demo.sqlite3 --days 7
PYTHONPATH=src python3 -m surveillance_pricing analyze --db demo.sqlite3 --output demo-report.md
```

The report separates `Controlled Principles`, where matched scenario pairs hold every other axis constant, from `Observational Principles`, where the report also lists co-varied axes that may be confounding the result.

To estimate which levers are worth testing first, run the built-in Monte Carlo sweep:

```sh
PYTHONPATH=src python3 -m surveillance_pricing run-sweeps --iterations 20000 --output sweep-report.md
```

After collecting prices manually or through an authorized collector, add observations:

```sh
PYTHONPATH=src python3 -m surveillance_pricing add-observation \
  --db price-lab.sqlite3 \
  --subject example_hotel_room \
  --scenario direct_desktop_logged_out \
  --total 219.41 \
  --subtotal 189.00 \
  --fees 18.50 \
  --taxes 11.91 \
  --currency USD \
  --source-url "https://example-hotel.test/rooms" \
  --evidence-path evidence/hotel-direct.png \
  --notes "Final checkout total before payment."
```

Then generate a report:

```sh
PYTHONPATH=src python3 -m surveillance_pricing analyze --db price-lab.sqlite3 --output report.md
```

## Research Boundaries

The lab is meant to support consumer-protection research with durable evidence. Recommended collection methods include official APIs, official ZIP/address/store selectors, consenting testers in real locations, clean browser profiles, and human-in-the-loop handling for login or CAPTCHA steps.

The project does not include tooling for bypassing CAPTCHA, spoofing GPS attestation, evading device integrity checks, rotating IP addresses to dodge blocks, or making automation impersonate a human.

## Scenario Templates

Built-in templates are available for:

- `hotel`
- `grocery-delivery`
- `restaurant-delivery`

Each template is a JSON plan with subjects and scenarios. Edit the generated file to replace example URLs, locations, basket metadata, dates, and account states with your actual experiment.

## Documentation

- [Architecture](docs/architecture.md)
- [Performance](docs/performance.md)
- [Lessons Learned](docs/lessons-learned.md)
