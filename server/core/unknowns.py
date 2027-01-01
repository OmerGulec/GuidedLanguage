import numpy as np
from numpy.typing import NDArray

from core.pack import Pack


def unknowns(values: NDArray[np.float64], pack: Pack) -> NDArray[np.float64]:
    """Of every passage of the pack."""
    misses = pack.appearance_probabilities * (1.0 - values[pack.appearance_columns])
    return np.bincount(pack.appearance_passages, weights=misses, minlength=len(pack.passages))


def unknowns_in(
    passages: NDArray[np.int32], values: NDArray[np.float64], pack: Pack
) -> NDArray[np.float64]:
    """Of the passages given alone, in their order, without going through the rest of the pack."""
    found, places = pack.appearances_in(passages)
    misses = pack.appearance_probabilities[found] * (1.0 - values[pack.appearance_columns[found]])
    return np.bincount(places, weights=misses, minlength=len(passages))
