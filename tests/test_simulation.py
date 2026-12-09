"""Shot-based simulation tests (R13.2).

Verifies that live counts come from Aer and sum to the shot count. Does NOT
require an exact 50/50 split at theta = pi/2, since observed frequency varies
between runs.
"""

import math

from app.simulation import DEFAULT_SHOTS, run_experiment


def test_counts_sum_to_shots_at_pi_over_2():
    result = run_experiment("rabi_ry", {"theta": math.pi / 2}, shots=DEFAULT_SHOTS)
    assert result["shots"] == 1024
    assert sum(result["counts"].values()) == 1024
    # Intentionally no assertion of a 50/50 split.


def test_counts_only_contain_single_bit_outcomes():
    result = run_experiment("rabi_ry", {"theta": math.pi / 3}, shots=DEFAULT_SHOTS)
    assert set(result["counts"].keys()) <= {"0", "1"}


def test_theta_zero_is_deterministic_all_zero():
    # Ry(0) leaves the state in |0>, so every shot must measure 0.
    result = run_experiment("rabi_ry", {"theta": 0.0}, shots=DEFAULT_SHOTS, seed=7)
    assert result["counts"].get("0") == 1024
    assert result["counts"].get("1", 0) == 0


def test_theta_pi_is_deterministic_all_one():
    # Ry(pi) maps |0> -> |1>, so every shot must measure 1.
    result = run_experiment("rabi_ry", {"theta": math.pi}, shots=DEFAULT_SHOTS, seed=7)
    assert result["counts"].get("1") == 1024
    assert result["counts"].get("0", 0) == 0
