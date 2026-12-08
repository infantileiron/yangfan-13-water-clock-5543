from random import Random


def demo_rows():
    rng = Random(52113)
    rows = []
    for split, code, size in (("训练", "C", 180), ("留出", "H", 48)):
        for index in range(size):
            drips = rng.uniform(29, 61)
            repeat = drips + rng.gauss(0, 1.25)
            deposit = rng.uniform(0.6, 15)
            start = rng.uniform(0.3, 11)
            water_temp = rng.uniform(19.9, 20.5)
            backlight = rng.uniform(540, 600)
            error = 0.21 * (drips - 45) ** 2 + 1.5 * deposit + 1.2 * start - 38 + rng.gauss(0, 0.7)
            rows.append({
                "sample_id": f"DQ-{code}{index + 1:03}",
                "split": split,
                "test_batch": f"DQ-{code}-{index // 24 + 1:02}",
                "drips": round(drips, 3),
                "repeat_drips": round(repeat, 3),
                "deposit": round(deposit, 3),
                "start_delay": round(start, 3),
                "water_temp": round(water_temp, 3),
                "backlight": round(backlight, 3),
                "clock_error": round(error, 3),
            })
    return rows
