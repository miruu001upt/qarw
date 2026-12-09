"""Ideal-physics tests for the Rabi lesson.

Verifies the ideal probability P(1) = sin^2(theta/2) at the key angles using
exact probabilities and a numerical tolerance (R13.1).
"""

import math

import pytest

from app.simulation import ideal_p1


@pytest.mark.parametrize(
    "theta, expected",
    [
        (0.0, 0.0),
        (math.pi / 2, 0.5),
        (math.pi, 1.0),
        (2 * math.pi, 0.0),
    ],
)
def test_ideal_p1_key_angles(theta, expected):
    assert ideal_p1(theta) == pytest.approx(expected, abs=1e-9)
