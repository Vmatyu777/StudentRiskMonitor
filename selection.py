from risk import LEVELS


def select(rows, filters, risk_only=False):
    for name, values in filters.items():
        if values:
            rows = rows[rows[name].isin(values)]
    if risk_only:
        rows = rows[rows.Риск.isin(LEVELS[:2])]
    return rows


def export(rows):
    return rows.to_csv(index=False, sep=";", decimal=",", float_format="%.3f").encode("utf-8-sig")
