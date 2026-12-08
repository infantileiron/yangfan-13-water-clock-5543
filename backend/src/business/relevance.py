import numpy as np
from scipy.stats import rankdata
from sklearn.feature_selection import mutual_info_regression


def estimate(features, actual):
    active = np.ptp(features, axis=0) > 0
    importance = np.zeros(features.shape[1], dtype=float)
    if active.any():
        importance[active] = mutual_info_regression(
            features[:, active], actual, n_neighbors=5, random_state=52113,
        )
    if not np.any(importance > 0):
        raise ValueError("所有测项的训练互信息为零，无法筛选。")

    ranks = rankdata(features, axis=0)
    centered = ranks - np.mean(ranks, axis=0)
    lengths = np.sqrt(np.sum(centered ** 2, axis=0))
    denominators = np.outer(lengths, lengths)
    correlation = np.zeros((features.shape[1], features.shape[1]), dtype=float)
    np.divide(centered.T @ centered, denominators, out=correlation, where=denominators != 0)
    return importance, np.clip(np.abs(correlation), 0, 1)
