"""Speed change -> expected change in deaths (a model, not a measurement).

Elvik, Vadeby, Hels & van Schagen (2019), Accident Analysis & Prevention 123,
exponential model, initial speeds up to 95 km/h: coefficient 0.081 for
fatalities (SE 0.003). It describes the mean speed of traffic on a road and is
built from studies outside India, so treat the output as an estimate for the
measured village stretch only.
"""
import math
BETA_FATAL = 0.081


def fatality_change(reduction_kmh, beta=BETA_FATAL):
    """Fractional fall in expected deaths for a fall in mean speed."""
    return 1 - math.exp(-beta * reduction_kmh)
