def collection_plan(results, evaluation):
    selected = [row for row in results if row["decision"] == "保留采集"]
    full_seconds = sum(row["seconds"] for row in results)
    reduced_seconds = sum(row["seconds"] for row in selected)
    eligible = evaluation["approved_for_proposal"]
    planned = selected if eligible else results
    return {
        "recommendation": "申请启用精简采集" if eligible else "维持完整采集",
        "working_fields": [row["field"] for row in planned],
        "candidate_fields": [row["field"] for row in selected],
        "time_saved_per_trial_seconds": full_seconds - reduced_seconds if eligible else 0,
        "evaluation": evaluation,
        "required_check": "保留标准 12 分钟走时实测和复核签发。",
    }
