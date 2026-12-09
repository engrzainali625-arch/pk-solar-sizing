# pk-solar-sizing

Pakistan Rooftop Solar Sizing & Net-Billing Payback Calculator (Python).

## What it does
From a home's monthly bill units, it sizes a rooftop solar system:
monthly units -> kWp -> panel count -> annual generation.

Worked example, Lahore, 600 units/month:
- 9 panels x 585W = 5.26 kWp installed
- About 7,390 kWh/year generation

Same 600 units/month in other cities (PSH: solarposition.org, NASA POWER):
- Quetta (6.02): 8 panels, 4.68 kWp, about 8,021 kWh/year
- Karachi (5.66): 8 panels, 4.68 kWp, about 7,541 kWh/year
- Multan / Peshawar (5.12): 9 panels, 5.26 kWp, about 7,675 kWh/year
- Islamabad (4.96): 9 panels, 5.26 kWp, about 7,435 kWh/year
- Faisalabad (4.85): 9 panels, 5.26 kWp, about 7,270 kWh/year

## Bill engine (example rates only)
`src/billing.py` calculates an energy-only bill slab by slab from
`data/tariffs_example.json`. The rates in that file are EXAMPLE placeholder
numbers, NOT NEPRA rates — replace them with verified rates from
nepra.org.pk before using it for a real bill. Fixed charges, taxes and
fuel adjustments are not included.

Example months, example rates:
- 600 units: Rs 13,500 energy charge
- 550 units: Rs 11,750 energy charge
- 620 units: Rs 14,300 energy charge
- 200 units (protected): Rs 2,250 energy charge
This is an **estimate, not 100% accurate**. Generation varies ±10-15% with
weather, shading, dust and temperature. NEPRA slab rates and the net-billing
buyback rate are NOT hard-coded here — check nepra.org.pk before publishing
any tariff number as fact. A site survey and DISCO approval are still needed
for a final design.

## Run it
```bash
python3 src/sizing.py
python3 -m pytest tests/ -q
```

## Cable check
`src/cable.py` checks a DC string cable (panels -> inverter) for current
capacity and voltage drop (3% design limit), using Isc x 1.25 as the
design current and IEC 60364-5-52 method C ampacities for PVC copper.
Example (assumed values, not a real install): Isc 14 A, Vmp 400 V,
15 m run, 4 mm2 cable -> design current 17.5 A, drop 2.26 V (0.56%),
passes. It is an estimate — confirm against the cable maker's
datasheet and derate for temperature, grouping and conduit.

## Status
Day 20, 1 Dec 2026: cable check added (`src/cable.py` + `tests/test_cable.py`,
7 new tests, verified locally; existing sizing/billing unchanged).
Built locally — NOT yet committed or pushed to GitHub; the daily 11:00
PKT run owns the commit/push. Next: Streamlit UI (Days 18-22).
