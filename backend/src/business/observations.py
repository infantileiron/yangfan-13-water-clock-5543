from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Measurement:
    code: str
    key: str
    label: str
    seconds: int


MEASUREMENTS = (
    Measurement("DQ-DRIPS", "drips", "称重换算滴速", 8),
    Measurement("DQ-REPEAT", "repeat_drips", "量杯复测滴速", 22),
    Measurement("DQ-DEPOSIT", "deposit", "拆洗沉积", 19),
    Measurement("DQ-START", "start_delay", "出水启动等待", 7),
    Measurement("DQ-TEMP", "water_temp", "台架水温", 5),
    Measurement("DQ-LIGHT", "backlight", "背光仪器读数", 6),
)


def split_trials(rows):
    batches = {}
    training, holdout = [], []
    for row in sorted(rows, key=lambda item: item["sample_id"]):
        batch = row["test_batch"]
        split = row["split"]
        if batches.setdefault(batch, split) != split:
            raise ValueError(f"{batch} 同时出现在训练和留出。请按完整测次划分。")
        (training if split == "训练" else holdout).append(row)
    if len(training) < 60 or len(holdout) < 24:
        raise ValueError("至少需要 60 个训练喷嘴试次及 24 个留出试次。")
    if len({row["clock_error"] for row in training}) < 5:
        raise ValueError("训练走时误差至少需要 5 个不同值。")
    return training, holdout


def arrays(trials):
    features = np.array([[row[item.key] for item in MEASUREMENTS] for row in trials])
    actual = np.array([row["clock_error"] for row in trials])
    return features, actual
