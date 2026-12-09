"""Tests for src/cable.py — hand-checked numbers, not magic values.

Check 1: L=15 m, I=17.5 A (14 A Isc x 1.25), A=4 mm2, rho=0.0172
  R one way = 0.0172*15/4 = 0.0645 ohm; Vd = 2*15*17.5*0.0172/4 = 2.2575 V
  at 400 V -> 0.564% drop. Ampacity 4 mm2 = 28 A >= 17.5 A. Passes.
Check 2: L=40 m, I=17.5 A, A=1.5 mm2
  Vd = 2*40*17.5*0.0172/1.5 = 16.05 V -> 4.01% at 400 V (fails 3% limit)
  and 16 A ampacity < 17.5 A (fails current too).
"""
import pytest

from src.cable import (ampacity, check_cable, design_current, next_size_up,
                       voltage_drop_percent, voltage_drop_volts)


def test_design_current_applies_1_25_factor():
    assert design_current(14) == pytest.approx(17.5)
    assert design_current(10) == pytest.approx(12.5)


def test_voltage_drop_hand_calculation():
    # 2 * 15 * 17.5 * 0.0172 / 4 = 2.2575 V
    assert voltage_drop_volts(15, 17.5, 4.0) == pytest.approx(2.2575)
    assert voltage_drop_percent(15, 17.5, 4.0, 400) == pytest.approx(0.564, abs=0.01)


def test_check_cable_passes_example():
    result = check_cable(length_m=15, short_circuit_current_a=14,
                         area_mm2=4.0, voltage_v=400)
    assert result["design_current_a"] == pytest.approx(17.5)
    assert result["ampacity_a"] == 28
    assert result["current_ok"] is True
    assert result["voltage_drop_percent"] == pytest.approx(0.56, abs=0.01)
    assert result["drop_ok"] is True
    assert result["passes"] is True
    assert result["recommendation"] is None


def test_check_cable_fails_long_thin_run():
    result = check_cable(length_m=40, short_circuit_current_a=14,
                         area_mm2=1.5, voltage_v=400)
    assert result["current_ok"] is False
    assert result["voltage_drop_percent"] == pytest.approx(4.01, abs=0.01)
    assert result["drop_ok"] is False
    assert result["passes"] is False
    assert result["recommendation"] == "Try 2.5 mm2 instead and re-check."


def test_ampacity_table_and_unknown_size():
    assert ampacity(6.0) == 36
    assert ampacity(10.0) == 50
    with pytest.raises(ValueError):
        ampacity(3.0)


def test_next_size_up():
    assert next_size_up(4.0) == 6.0
    assert next_size_up(35.0) is None


def test_invalid_inputs_rejected():
    with pytest.raises(ValueError):
        design_current(0)
    with pytest.raises(ValueError):
        voltage_drop_volts(0, 10, 4.0)
    with pytest.raises(ValueError):
        voltage_drop_percent(15, 17.5, 4.0, 0)
