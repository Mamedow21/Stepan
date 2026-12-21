import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from records.models import Grade


def summary():
    fields = [
        "student_id",
        "student__group__code",
        "student__group__course",
        "subject__title",
        "semester",
        "grade",
    ]
    df = pd.DataFrame(
        Grade.objects.values_list(*fields),
        columns=["id", "group", "course", "subject", "semester", "grade"],
    )
    result = {"groups": {}, "subjects": {}, "risk": {}, "samples": 0}
    if df.empty:
        return result
    for key in ("group", "subject"):
        stats = df.groupby(key).grade.describe().fillna(0).round(3)
        result[key + "s"] = stats.to_dict("index")
    train, labels, current = [], [], {}
    for sid, part in df.groupby("id"):
        periods = dict(list(part.groupby("semester")))
        for sem, rows in periods.items():
            x = rows.grade.to_numpy()
            features = [np.mean(x), np.min(x), np.std(x), rows.course.iloc[0]]
            if sem + 1 in periods:
                train.append(features)
                labels.append(int(periods[sem + 1].grade.min() == 2))
            current[int(sid)] = features
    result["samples"] = len(train)
    if len(set(labels)) == 2:
        model = LogisticRegression().fit(train, labels)
        probs = model.predict_proba(list(current.values()))[:, 1]
        result["risk"] = dict(zip(current, probs.round(3).tolist()))
    return result
