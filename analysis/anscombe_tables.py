"""make_anscombe_lookup and make_inverse_lookup of anscombe_transform 1.0.1, copied, its module needs zarr"""
import numpy as np


def make_anscombe_lookup(
    conversion_gain: float,
    input_max: int = 0x7FFF,
    zero_level: int = 0,
    beta: float = 0.5,
    output_type: str = "uint8",
) -> np.ndarray:
    """
    Compute the Anscombe lookup table.

    The lookup converts a linear grayscale image into a uniform variance image
    by applying the Anscombe variance-stabilizing transformation.

    Parameters
    ----------
    conversion_gain : float
        Estimated signal intensity increase per quantum (e.g. photon).
    input_max : int, optional
        The maximum value in the input data, by default 0x7FFF (32767).
    zero_level : int, optional
        Signal level when no photons are recorded, by default 0.
    beta : float, optional
        The grayscale quantization step expressed in units of noise std dev, by default 0.5.
    output_type : str, optional
        NumPy dtype string for output array, by default "uint8".

    Returns
    -------
    np.ndarray
        Lookup table array for Anscombe transformation.
    """
    xx = (np.r_[: input_max + 1] - zero_level) / conversion_gain  # input expressed in photon rates
    zero_slope = 1 / beta / np.sqrt(3 / 8)  # slope for negative values
    offset = zero_level * zero_slope / conversion_gain
    lookup_table = np.round(
        offset
        + (xx < 0) * (xx * zero_slope)
        + (xx >= 0) * (2.0 / beta * (np.sqrt(np.maximum(0, xx) + 3 / 8) - np.sqrt(3 / 8)))
    )
    lookup = lookup_table.astype(output_type)
    assert np.diff(lookup_table).min() >= 0, "non-monotonic lookup generated"
    return lookup


def make_inverse_lookup(lookup_table: np.ndarray, output_type="int16") -> np.ndarray:
    """
    Compute the inverse lookup table for a monotonic forward lookup table.

    The inverse table is indexed by encoded level: entry ``k`` holds the midpoint of the
    range of input values that encode to level ``k`` (rounded down for an integer
    ``output_type``). When the forward table skips a level
    (no input encodes to it, as happens at low conversion gains), its entry is interpolated
    linearly between the neighbouring levels. The table has ``lookup_table.max() + 1``
    entries; `lookup` clamps larger levels to the last entry.

    Parameters
    ----------
    lookup_table : np.ndarray
        Monotonic forward lookup table. If the table wraps around because its levels
        overflow the encoded dtype, only the part before the first wrap is used.
    output_type : str, optional
        NumPy dtype string for output array, by default "int16".

    Returns
    -------
    np.ndarray
        Inverse lookup table that maps encoded values back to original values.
    """
    levels = np.asarray(lookup_table).astype(np.int64)
    # Keep the monotonic part only: levels past an overflow of the encoded dtype wrap around.
    wraps = np.flatnonzero(np.diff(levels) < 0)
    if wraps.size:
        levels = levels[: wraps[0] + 1]
    present, first = np.unique(levels, return_index=True)  # first input of each level
    _, last = np.unique(levels[::-1], return_index=True)  # last input of each level
    last = levels.size - 1 - last
    midpoints = (first + last) / 2
    # Index by the level itself, not by its rank among the levels present.
    inverse = np.interp(np.arange(present[-1] + 1), present, midpoints)
    return inverse.astype(output_type)

