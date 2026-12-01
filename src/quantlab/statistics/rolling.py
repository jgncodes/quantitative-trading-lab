"""trailing window statistics on prices, returns or spreads"""

from quantlab.statistics._validation import TimeSeries, as_frame, integer, restore


def rolling_mean(data: TimeSeries, window: int) -> TimeSeries:
    """Trailing mean requires a complete window, including the current row"""
    integer(window, "window")
    frame = as_frame(data)
    return restore(frame.rolling(window, min_periods=window).mean(), data)


def rolling_std(data: TimeSeries, window: int, *, ddof: int = 1) -> TimeSeries: 
    """Trailing standard deviation with explicit degrees of freedom"""
    integer(window, "window")
    integer(ddof, "ddof", minimum=0)

    if ddof >= window:
        raise ValueError("ddof must be smaller than window.")
    
    frame = as_frame(data)
    return restore(frame.rolling(window, min_periods=window).std(ddof=ddof), data)


def z_score( 
    data: TimeSeries, window: int, *, ddof: int = 1, lag: int = 0
) -> TimeSeries:
    """Standardize each row against its trailing window ending lag rows earlier"""
    integer(lag, "lag", minimum=0)
    frame = as_frame(data)
    mean = rolling_mean(frame, window).shift(lag)
    std = rolling_std(frame, window, ddof=ddof).shift(lag)
    # Constant windows have undefined z-scores.
    result = (frame - mean) / std.where(std > 0)
    return restore(result, data)
