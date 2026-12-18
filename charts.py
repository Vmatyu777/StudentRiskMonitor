import plotly.graph_objects as go

from risk import COLORS, LEVELS


def distribution(rows):
    counts = rows.Риск.value_counts().reindex(LEVELS, fill_value=0)
    fig = go.Figure(go.Pie(labels=LEVELS, values=counts.tolist(), hole=0.74,
                           sort=False, textinfo="none", marker_colors=list(COLORS.values()),
                           hovertemplate="%{label} · %{value}<extra></extra>"))
    fig.add_annotation(text=f"<b>{len(rows)}</b>", showarrow=False, font_size=28)
    fig.update_layout(height=185, showlegend=False, margin=dict(t=10, b=10, l=0, r=0))
    return fig


def trend(series, metric):
    attendance = metric == "Посещаемость"
    fig = go.Figure(go.Scatter(
        x=series.Неделя.tolist(), y=series[metric].round(2).tolist(),
        mode="lines+markers", line=dict(color="#245AC2", width=3),
        marker_size=7, connectgaps=False,
        hovertemplate="Неделя %{x} · %{y}<extra></extra>"))
    fig.add_hline(y=75 if attendance else 3, line_dash="dot", line_color="#BD3649")
    fig.update_xaxes(dtick=1, title="Неделя")
    fig.update_yaxes(range=[0, 105] if attendance else [1.9, 5.1],
                     ticksuffix="%" if attendance else "")
    fig.update_layout(height=235, margin=dict(t=10, b=10, l=10, r=10))
    return fig
