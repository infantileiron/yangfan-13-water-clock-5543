from .evaluation import compare
from .handoff import collection_plan
from .observations import arrays, split_trials
from .relevance import estimate
from .selection import choose


def analyze(rows, parameter):
    training, holdout = split_trials(rows)
    train_x, train_y = arrays(training)
    holdout_x, holdout_y = arrays(holdout)
    importance, correlation = estimate(train_x, train_y)
    fields, results = choose(importance, correlation, parameter)
    evaluation = compare(train_x, train_y, holdout_x, holdout_y, fields)
    plan = collection_plan(results, evaluation)
    return {
        "summary": f"筛选出 {len(fields)} 项快测；留出对照建议{plan['recommendation']}。",
        "rows": results,
        "collection_plan": plan,
        "metrics": [
            {"label": "完整字段留出 MAE（s）", "value": evaluation["full_mae_seconds"]},
            {"label": "候选字段留出 MAE（s）", "value": evaluation["reduced_mae_seconds"]},
            {"label": "预计每轮节省（s）", "value": plan["time_saved_per_trial_seconds"]},
            {"label": "独立留出喷嘴试次", "value": len(holdout)},
        ],
        "notes": [
            "互信息与冗余统计都来自训练测次，留出测次仅用于精简提案护栏。",
            "基线是训练数据标准化后的加权近邻回归，走时误差仍由正式台架实测确认。",
        ],
    }
