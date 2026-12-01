"""Cross asset statistics on common complete case return sample"""

import pandas as pd
from quantlab.statistics._validation import as_frame, integer


def _complete_returns(returns: pd.DataFrame, min_observations: int) -> pd.DataFrame:
    integer(min_observations, "min_observations", minimum=2)

    frame = as_frame(returns).dropna(how="any")

    if len(frame) < min_observations:
        raise ValueError("Insufficient complete return observations.")
    
    return frame


def correlation_matrix(
    returns: pd.DataFrame, *, min_observations: int = 2
) -> pd.DataFrame:
    """Pearson correlations on shared rows; constant correlations are NaN"""
    return _complete_returns(returns, min_observations).corr(method="pearson")


def covariance_matrix(
    returns: pd.DataFrame, *, min_observations: int = 2, ddof: int = 1
) -> pd.DataFrame:
    """Covariance on shared rows, avoiding pairwise-sample inconsistencies"""
    integer(ddof, "ddof", minimum=0)

    frame = _complete_returns(returns, min_observations)

    if ddof >= len(frame):
        raise ValueError("ddof must be smaller than the complete sample size.")
    
    return frame.cov(ddof=ddof)
