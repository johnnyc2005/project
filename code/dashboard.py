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
    "New York City": "#003087",
    "Syracuse": "#f76900",
    "Buffalo": "#C60C30",
    "Monticello": "#2e6f40",
    "Montauk": "#bb927a",
}


@st.cache_data
def load_data():
    daily = pd.read_csv(f"{WODIR}/daily_weather.csv", parse_dates=["date"])
    summary = pd.read_csv(f"{WODIR}/winter_summary.csv")
    return daily, summary


def make_violin(daily, order):
    fig, ax = plt.subplots(figsize=(11, 4))
    sns.violinplot(data=daily, x="city", y="low_f", order=order, ax=ax, cut=0)
    ax.set_title("Overnight lows on winter days")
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

if "Syracuse" in picked and "New York City" in picked:
    syr = typical[typical["city"] == "Syracuse"]["total_snow_in"].iloc[0]
    nyc = typical[typical["city"] == "New York City"]["total_snow_in"].iloc[0]
    st.info(f"Syracuse gets {syr / nyc:.1f} times as much snow as New York City.")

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
        st.bar_chart(typ, x="city", y="total_snow_in")

with tab2:
    st.pyplot(make_violin(days, list(typ["city"])))

with tab3:
    st.write("Snow (inches) by winter and city")
    st.dataframe(snow_table(summ))
    st.dataframe(summ, hide_index=True)
    st.download_button("Download CSV", summ.to_csv(index=False),
                       "winter_summary.csv")