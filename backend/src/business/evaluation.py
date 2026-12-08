from sklearn.metrics import mean_absolute_error
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def holdout_error(train_x, train_y, holdout_x, holdout_y):
    model = make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=7, weights="distance"))
    predictions = model.fit(train_x, train_y).predict(holdout_x)
    return float(mean_absolute_error(holdout_y, predictions))


def compare(train_x, train_y, holdout_x, holdout_y, selected):
    full = holdout_error(train_x, train_y, holdout_x, holdout_y)
    reduced = holdout_error(train_x[:, selected], train_y, holdout_x[:, selected], holdout_y)
    increase = reduced - full
    allowed = max(full * 0.1, 0.5)
    return {
        "full_mae_seconds": round(full, 4),
        "reduced_mae_seconds": round(reduced, 4),
        "increase_seconds": round(increase, 4),
        "allowed_increase_seconds": round(allowed, 4),
        "approved_for_proposal": bool(increase <= allowed),
    }
