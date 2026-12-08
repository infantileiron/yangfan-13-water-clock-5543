from .observations import MEASUREMENTS

MIN_INFORMATION = 0.06
MAX_FIELDS = 4


def choose(importance, correlation, redundant_cutoff):
    order = sorted(range(len(MEASUREMENTS)), key=lambda i: (-importance[i], MEASUREMENTS[i].seconds, i))
    retained = []
    results = []
    for index in order:
        measurement = MEASUREMENTS[index]
        duplicate_of = max(retained, key=lambda other: correlation[index, other], default=None)
        overlap = correlation[index, duplicate_of] if duplicate_of is not None else 0.0
        overlap_field = ""
        if importance[index] < MIN_INFORMATION:
            decision = "低信息"
        elif overlap >= redundant_cutoff:
            decision = "重复测项"
            overlap_field = MEASUREMENTS[duplicate_of].key
        elif len(retained) == MAX_FIELDS:
            decision = "超出采集预算"
        else:
            retained.append(index)
            decision = "保留采集"
        results.append({
            "sample_id": measurement.code,
            "field": measurement.key,
            "label": measurement.label,
            "mi_nats": round(float(importance[index]), 4),
            "overlap_field": overlap_field,
            "rank_correlation": round(float(overlap), 4),
            "seconds": measurement.seconds,
            "decision": decision,
        })
    if not retained:
        raise ValueError("没有测项达到最低训练互信息要求。")
    return retained, results
