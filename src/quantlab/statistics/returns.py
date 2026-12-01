"""simple and logarithmic returns without filling gaps"""

import numpy as np
import pandas as pd

from quantlab.statistics._validation import TimeSeries, as_frame, restore


def simple_returns(prices: TimeSeries) -> TimeSeries:
    """Return fractional changes the first row and missing pairs are NaN"""
    frame = as_frame(prices, positive=True)
    return restore(frame / frame.shift(1) - 1.0, prices)


def log_returns(prices: TimeSeries) -> TimeSeries:
    """Return differences of natural log prices without bridging missing rows"""
    frame = as_frame(prices, positive=True)

    logged = pd.DataFrame(
        np.log(frame.to_numpy(dtype=np.float64)),
        index=frame.index,
        columns=frame.columns,
    )

    return restore(logged.diff(), prices)
