"""Gem Check: capture records and resonance fits for Uncut Gem sweeps."""

__version__ = "0.3.10"

GAMMA_MHZ_PER_MT = 28.025  # NV electron gyromagnetic ratio, about 28 MHz per mT
ZERO_FIELD_SPLITTING_MHZ = 2870.0  # NV ground state, room temperature


def splitting_step_mt(step_mhz):
    """Field change along an NV axis for one table step in the splitting.

    The fit uses B = (change in splitting) / (2 * gamma). This is a unit
    conversion, not an accuracy floor or an acceptance threshold.
    """
    return float(step_mhz) / (2.0 * GAMMA_MHZ_PER_MT)


def one_dip_step_mt(step_mhz):
    """Field change along an NV axis if one dip moves by one table step.

    That is (change in one dip frequency) / gamma. Also a unit conversion,
    not an accuracy floor.
    """
    return float(step_mhz) / GAMMA_MHZ_PER_MT
