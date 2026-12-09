"""Cable check for a rooftop solar system (estimate, not a final design).

Checks the DC string cable (panels -> inverter) and, with the same
single-phase two-wire maths, the AC output cable:

  1. Current capacity: design current must fit the cable's ampacity.
  2. Voltage drop: must stay within the design limit (3% here).

Formulas (copper, 20 C):
  resistance of one run  R = rho * L / A
  voltage drop (go + return)  Vd = 2 * L * I * rho / A
  rho = 0.0172 ohm.mm2/m for copper

Design current uses the usual 1.25 safety factor on short-circuit
current (IEC 62548 / NEC 690.8 style): I_design = Isc * 1.25.

Ampacity values are the conservative IEC 60364-5-52 Table B.52.3
figures for PVC-insulated copper, two loaded conductors, method C
(on a wall / in free air), 30 C, no derating. Real installs need
derating for temperature, grouping and conduit — this check says so
when it matters, it does not hide it.

This is a sizing sanity check. A site survey, the inverter manual
and the cable maker's datasheet still decide the final cable.
"""

COPPER_RESISTIVITY = 0.0172  # ohm.mm2/m at 20 C

# Ampacity (A) for copper, PVC, 2 loaded conductors, method C, 30 C.
AMPACITY_COPPER_PVC = {
    1.5: 16,
    2.5: 21,
    4.0: 28,
    6.0: 36,
    10.0: 50,
    16.0: 68,
    25.0: 89,
    35.0: 110,
}

VOLTAGE_DROP_LIMIT_PERCENT = 3.0
DESIGN_CURRENT_FACTOR = 1.25

CABLE_SIZES = sorted(AMPACITY_COPPER_PVC)


def design_current(short_circuit_current_a):
    """Design current with the 1.25 safety factor applied to Isc."""
    if short_circuit_current_a <= 0:
        raise ValueError("Short-circuit current must be positive.")
    return short_circuit_current_a * DESIGN_CURRENT_FACTOR


def voltage_drop_volts(length_m, current_a, area_mm2,
                       resistivity=COPPER_RESISTIVITY):
    """Voltage drop (V) for a two-wire run of one-way length length_m."""
    if length_m <= 0:
        raise ValueError("Cable length must be positive.")
    if current_a < 0:
        raise ValueError("Current must not be negative.")
    if area_mm2 <= 0:
        raise ValueError("Cable area must be positive.")
    return 2 * length_m * current_a * resistivity / area_mm2


def voltage_drop_percent(length_m, current_a, area_mm2, voltage_v,
                         resistivity=COPPER_RESISTIVITY):
    """Voltage drop as a percentage of the circuit voltage."""
    if voltage_v <= 0:
        raise ValueError("Circuit voltage must be positive.")
    drop = voltage_drop_volts(length_m, current_a, area_mm2, resistivity)
    return drop / voltage_v * 100


def ampacity(area_mm2):
    """Rated current (A) for a cable size; raises ValueError if unknown."""
    if area_mm2 not in AMPACITY_COPPER_PVC:
        raise ValueError(
            f"Unknown cable size: {area_mm2} mm2. Known sizes: "
            + ", ".join(str(s) for s in CABLE_SIZES))
    return AMPACITY_COPPER_PVC[area_mm2]


def next_size_up(area_mm2):
    """Next larger standard size, or None if already the largest."""
    for size in CABLE_SIZES:
        if size > area_mm2:
            return size
    return None


def check_cable(length_m, short_circuit_current_a, area_mm2, voltage_v,
                limit_percent=VOLTAGE_DROP_LIMIT_PERCENT):
    """Check one cable run. Returns a dict with pass/fail per rule.

    length_m: one-way cable length (panels to inverter), metres.
    short_circuit_current_a: string Isc in amps.
    area_mm2: cable cross-section, e.g. 4.0.
    voltage_v: string operating voltage (Vmp for DC, 230 for AC 1-phase).
    """
    current = design_current(short_circuit_current_a)
    drop_v = voltage_drop_volts(length_m, current, area_mm2)
    drop_pct = drop_v / voltage_v * 100
    rated = ampacity(area_mm2)
    current_ok = current <= rated
    drop_ok = drop_pct <= limit_percent
    recommendation = None
    if not (current_ok and drop_ok):
        bigger = next_size_up(area_mm2)
        if bigger is None:
            recommendation = ("Largest table size still fails — split the "
                              "string, shorten the run, or get a designer "
                              "to check it.")
        else:
            recommendation = (f"Try {bigger:g} mm2 instead and re-check.")
    return {
        "length_m": length_m,
        "design_current_a": round(current, 2),
        "area_mm2": area_mm2,
        "ampacity_a": rated,
        "current_ok": current_ok,
        "voltage_drop_v": round(drop_v, 2),
        "voltage_drop_percent": round(drop_pct, 2),
        "drop_limit_percent": limit_percent,
        "drop_ok": drop_ok,
        "passes": current_ok and drop_ok,
        "recommendation": recommendation,
        "note": ("Estimate only: ampacity is IEC 60364-5-52 method C at "
                 "30 C with no derating for temperature, grouping or "
                 "conduit. Confirm against the cable maker's datasheet."),
    }


if __name__ == "__main__":
    # Worked example — values are ASSUMED for illustration, not measured:
    # one string, Isc 14 A, Vmp 400 V, 15 m one-way run, 4 mm2 cable.
    result = check_cable(length_m=15, short_circuit_current_a=14,
                         area_mm2=4.0, voltage_v=400)
    print("DC string cable check (example values, not a real install):")
    print(f"  Design current: {result['design_current_a']} A "
          f"(Isc 14 A x 1.25)")
    print(f"  Cable: {result['area_mm2']:g} mm2, rated "
          f"{result['ampacity_a']} A — current OK: {result['current_ok']}")
    print(f"  Voltage drop: {result['voltage_drop_v']} V "
          f"({result['voltage_drop_percent']}% of 400 V, "
          f"limit {result['drop_limit_percent']}%) — "
          f"drop OK: {result['drop_ok']}")
    print(f"  Passes: {result['passes']}")
    print(f"  {result['note']}")
