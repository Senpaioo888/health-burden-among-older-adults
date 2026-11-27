# ===== India Older-Adult Health Dashboard (Google Colab, single cell) =====
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "-q", "install", "plotly", "ipywidgets", "pandas"], check=False)

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots
import ipywidgets as w
from IPython.display import display, clear_output

try:  # lets ipywidgets work in Colab
    from google.colab import output
    output.enable_custom_widget_manager()
    pio.renderers.default = "colab"
except Exception:
    pass  # not in Colab; plotly picks its own renderer

# Data: PMC12337515 Table 2, Indians aged 60+, n = 21,925, 2011–12
health = pd.DataFrame({
    "Condition": ["Blood Pressure", "Diabetes", "Cataract", "Asthma", "Heart Morbidity",
                  "Tuberculosis", "Mental Illness", "Epilepsy", "Cancer", "Leprosy"],
    "Group": ["Non-communicable", "Non-communicable", "Sensory/Neuro/Mental", "Non-communicable",
              "Non-communicable", "Infectious", "Sensory/Neuro/Mental", "Sensory/Neuro/Mental",
              "Non-communicable", "Infectious"],
    "With": [2734, 1591, 1223, 957, 672, 164, 112, 89, 52, 33],
    "Without": [19191, 20334, 20702, 20968, 21253, 21761, 21813, 21836, 21873, 21892],
    "Per_1000": [125, 73, 56, 44, 31, 7, 5, 4, 2, 2],
    "Prev_pct": [11.4, 6.6, 5.8, 4.7, 2.8, 0.9, 0.6, 0.4, 0.2, 0.2],
    "CI_low": [10.9, 6.3, 5.3, 4.2, 2.5, 0.7, 0.5, 0.3, 0.2, 0.1],
    "CI_high": [12.0, 7.1, 6.4, 5.2, 3.0, 1.1, 0.8, 0.5, 0.3, 0.2],
})
GROUP_COLORS = {"Non-communicable": "#0f62fe", "Sensory/Neuro/Mental": "#8a3ffc", "Infectious": "#ff832b"}
MEASURES = {"Prevalence (% weighted)": "Prev_pct", "Cases per 1,000": "Per_1000", "People in sample": "With"}

grp_dd = w.Dropdown(options=["All groups"] + list(GROUP_COLORS), description="Group:")
met_dd = w.Dropdown(options=list(MEASURES), description="Measure:", layout=w.Layout(width="320px"))
out = w.Output()

def draw(_=None):
    with out:
        clear_output(wait=True)
        d = health if grp_dd.value == "All groups" else health[health.Group == grp_dd.value]
        m = MEASURES[met_dd.value]
        d = d.sort_values(m, ascending=False)
        top = d.iloc[0]
        print(f"Older adults sampled: 21,925 | Conditions shown: {len(d)} | "
              f"Most common: {top.Condition} ({top.Prev_pct}%) | "
              f"Combined prevalence: {d.Prev_pct.sum():.1f}% | With 2+ conditions: 6.9%")

        fig = make_subplots(
            rows=3, cols=2,
            specs=[[{"type": "xy"}, {"type": "domain"}],
                   [{"type": "xy"}, {"type": "xy"}],
                   [{"type": "xy"}, {"type": "domain"}]],
            subplot_titles=(met_dd.value + " by condition", "Disease groups (combined %)",
                            "95% confidence interval (%)", "Share of all reported conditions (%)",
                            "Times as common as tuberculosis (0.9%)", "Living with 2+ conditions"))
        colors = d.Group.map(GROUP_COLORS)
        fig.add_trace(go.Bar(x=d.Condition, y=d[m], marker_color=colors), row=1, col=1)
        fig.add_trace(go.Pie(labels=list(GROUP_COLORS), values=[25.7, 6.8, 1.1], hole=.5,
                             marker=dict(colors=list(GROUP_COLORS.values()))), row=1, col=2)
        fig.add_trace(go.Scatter(
            x=d.Prev_pct, y=d.Condition, mode="markers",
            marker=dict(size=9, color=colors),
            error_x=dict(type="data", symmetric=False,
                         array=(d.CI_high - d.Prev_pct), arrayminus=(d.Prev_pct - d.CI_low))), row=2, col=1)
        share = (d.Prev_pct / health.Prev_pct.sum() * 100).round(1)
        fig.add_trace(go.Bar(x=share, y=d.Condition, orientation="h", marker_color=colors), row=2, col=2)
        tb = d[d.Condition != "Tuberculosis"]
        fig.add_trace(go.Bar(x=tb.Condition, y=(tb.Prev_pct / 0.9).round(1),
                             marker_color=["#da1e28" if v < 0.9 else "#8a3ffc" for v in tb.Prev_pct]),
                      row=3, col=1)
        fig.add_trace(go.Pie(labels=["No comorbidity", "Comorbidity"], values=[93.1, 6.9], hole=.5,
                             marker=dict(colors=["#009d9a", "#da1e28"])), row=3, col=2)
        fig.update_yaxes(autorange="reversed", row=2, col=1)
        fig.update_yaxes(autorange="reversed", row=2, col=2)
        fig.update_layout(height=1000, showlegend=False, template="plotly_white",
                          title="Health Burden among Older Adults in India (aged 60+, 2011–12)")
        fig.show()
        display(d[["Condition", "Group", "With", "Without", "Per_1000", "Prev_pct", "CI_low", "CI_high"]]
                .reset_index(drop=True))
        print("Source: PMC12337515, Table 2. Self-reported data from 2011–12; "
              "group and share figures count overlapping cases more than once.")

grp_dd.observe(draw, names="value")
met_dd.observe(draw, names="value")
display(w.HBox([grp_dd, met_dd]), out)
draw()
