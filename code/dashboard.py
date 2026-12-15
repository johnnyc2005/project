'''Module 4: dashboard.py
This module reads the csv files made by project.py
and shows them in a streamlit dashboard.
'''
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns
import streamlit as st

from tables import average_winter, snow_table

WODIR = "data/processed"
COLORS = {
    "New York City": "#257de0",
    "Syracuse": "#f47230",
    "Buffalo": "#00b894",
    "Monticello": "#f2a600",
    "Montauk": "#ee7fac",
}


@st.cache_data
def load_data():
    daily = pd.read_csv(f"{WODIR}/daily_weather.csv", parse_dates=["date"])
    summary = pd.read_csv(f"{WODIR}/winter_summary.csv")
    return daily, summary


def make_violin(daily, order):
    fig, ax = plt.subplots(figsize=(11, 4))
    sns.violinplot(data=daily, x="city", y="low_f", order=order, ax=ax, cut=0)
    ax.set_title("Distribution of winter temperatures")
    ax.set_xlabel("")
    ax.set_ylabel("Overnight low (F)")
    return fig


st.set_page_config(page_title="Snow Belt vs. the City", layout="wide")
st.title("Snow Belt vs. the City")
st.caption("Winters (Dec-Feb) from 2015-16 to 2025-26. Data from Open-Meteo.")

daily, summary = load_data()
typical = average_winter(summary)

cities = list(typical["city"])
picked = st.multiselect("Cities", cities, default=cities)
if len(picked) == 0:
    st.warning("Pick at least one city.")
    st.stop()

typ = typical[typical["city"].isin(picked)]
summ = summary[summary["city"].isin(picked)]
days = daily[daily["city"].isin(picked)]

st.subheader("A typical winter")
cols = st.columns(len(typ))
for col, row in zip(cols, typ.itertuples()):
    col.metric(row.city, f"{row.total_snow_in:.0f} in of snow")
    col.caption(f"{row.snow_days:.0f} snow days, "
                f"{row.freezing_days:.0f} days below freezing")

others = [city for city in picked if city != "Syracuse"]
if "Syracuse" in picked and len(others) == 1:
    other = others[0]
    syr = typical[typical["city"] == "Syracuse"]["total_snow_in"].iloc[0]
    oth = typical[typical["city"] == other]["total_snow_in"].iloc[0]
    st.info(f"Syracuse gets {syr / oth:.1f} times as much snow as {other}.")

tab1, tab2, tab3 = st.tabs(["Snowfall", "Temperatures", "Data"])

with tab1:
    left, right = st.columns([2, 1])
    with left:
        fig = px.line(summ, x="season", y="total_snow_in", color="city",
                      markers=True, color_discrete_map=COLORS,
                      title="Total snow each winter")
        st.plotly_chart(fig)
    with right:
        st.write("Average snow per winter (inches)")
        bars = typ.assign(color=typ["city"].map(COLORS))
        st.bar_chart(bars, x="city", y="total_snow_in", color="color")

with tab2:
    st.pyplot(make_violin(days, list(typ["city"])))

with tab3:
    st.write("Snow (inches) by winter and city")
    st.dataframe(snow_table(summ))
    st.dataframe(summ, hide_index=True)
    st.download_button("Download CSV", summ.to_csv(index=False),
                       "winter_summary.csv")