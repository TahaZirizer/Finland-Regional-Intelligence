"""Finland Regional Intelligence - Streamlit dashboard.

Run with:  streamlit run app.py
"""

import plotly.express as px
import streamlit as st

from src.analysis import calculate_population_growth, correlation
from src.config import DATABASE_PATH, HOME_MUNICIPALITY, UNIVERSITY_CITIES
from src.database import load_view

st.set_page_config(page_title="Finland Regional Intelligence", layout="wide")


@st.cache_data(show_spinner=False)
def load_data():
    if not DATABASE_PATH.exists():
        from src.pipeline import run_pipeline
        run_pipeline()
    return load_view()


with st.spinner("Loading data from Statistics Finland (first run takes a minute)..."):
    data = load_data()

population = data[["Municipality", "Municipality_Code", "Year", "Population"]]
unemployment = data.dropna(subset=["Unemployment_Rate"])
has_unemployment = not unemployment.empty

names = (data[["Municipality_Code", "Municipality"]].drop_duplicates()
         .set_index("Municipality_Code")["Municipality"].sort_values())
codes = list(names.index)

# ---------------- Sidebar ----------------
st.sidebar.title("Settings")

home = st.sidebar.selectbox(
    "Municipality", codes,
    index=codes.index(HOME_MUNICIPALITY) if HOME_MUNICIPALITY in codes else 0,
    format_func=names.get,
)

min_year, max_year = int(data["Year"].min()), int(data["Year"].max())
start_year, end_year = st.sidebar.slider(
    "Years", min_year, max_year, (min_year, max_year)
)
if start_year == end_year:
    st.sidebar.warning("Pick two different years.")
    st.stop()

default_compare = [c for c in UNIVERSITY_CITIES if c in codes and c != home][:5]
compare = st.sidebar.multiselect(
    "Compare with", codes, default=default_compare, format_func=names.get
)

if st.sidebar.button("Refresh data from Statistics Finland"):
    from src.pipeline import run_pipeline
    with st.spinner("Downloading..."):
        run_pipeline()
    st.cache_data.clear()
    st.rerun()

st.sidebar.caption("Source: Statistics Finland, StatFin (tables 11ra and 115x).")

# ---------------- Header ----------------
st.title("Finland Regional Intelligence")
st.write("Population and unemployment trends across Finnish municipalities, "
         "built on official open data from Statistics Finland.")

growth = calculate_population_growth(population, start_year, end_year)
home_growth = growth[growth["Municipality_Code"] == home].iloc[0]
home_name = names[home]

k1, k2, k3, k4 = st.columns(4)
k1.metric(f"Population {end_year}", f"{int(home_growth['Population_end']):,}".replace(",", " "))
k2.metric(f"Change {start_year}-{end_year}", f"{home_growth['Growth_Percentage']:+.1f} %")
k3.metric("Average yearly growth", f"{home_growth['Annual_Growth_Percentage']:+.2f} %")
rank = int(growth["Growth_Percentage"].rank(ascending=False, method="min")[growth["Municipality_Code"] == home].iloc[0])
k4.metric("Growth rank", f"{rank} / {len(growth)}")

tabs = st.tabs(["Population", "Compare", "Rankings", "Unemployment", "Data"])

# ---------------- Population ----------------
with tabs[0]:
    hist = population[(population["Municipality_Code"] == home)
                      & population["Year"].between(start_year, end_year)]
    fig = px.line(hist, x="Year", y="Population", markers=True,
                  title=f"{home_name}: population on 31 December")
    st.plotly_chart(fig, width="stretch")

# ---------------- Compare ----------------
with tabs[1]:
    selected = [home] + [c for c in compare if c != home]
    sub = population[population["Municipality_Code"].isin(selected)
                     & population["Year"].between(start_year, end_year)].copy()
    base = sub[sub["Year"] == start_year].set_index("Municipality_Code")["Population"]
    sub["Index"] = sub["Population"] / sub["Municipality_Code"].map(base) * 100

    fig = px.line(sub, x="Year", y="Index", color="Municipality",
                  title=f"Population index ({start_year} = 100)")
    fig.add_hline(y=100, line_dash="dot", line_color="grey")
    st.plotly_chart(fig, width="stretch")

    table = growth[growth["Municipality_Code"].isin(selected)][
        ["Municipality", "Population_start", "Population_end",
         "Population_Change", "Growth_Percentage", "Annual_Growth_Percentage"]]
    st.dataframe(table, hide_index=True, width="stretch")

# ---------------- Rankings ----------------
with tabs[2]:
    n = st.slider("How many municipalities", 5, 30, 15)
    left, right = st.columns(2)
    top = growth.head(n).iloc[::-1]
    bottom = growth.tail(n)
    left.plotly_chart(px.bar(top, x="Growth_Percentage", y="Municipality", orientation="h",
                             title=f"Fastest growing {start_year}-{end_year} (%)"),
                      width="stretch")
    right.plotly_chart(px.bar(bottom, x="Growth_Percentage", y="Municipality", orientation="h",
                              title=f"Fastest declining {start_year}-{end_year} (%)"),
                       width="stretch")
    st.caption("Municipal mergers can affect long-term comparisons; the data uses "
               "today's municipality boundaries.")

# ---------------- Unemployment ----------------
with tabs[3]:
    if not has_unemployment:
        st.info("Unemployment data is not available. Use 'Refresh data' in the sidebar.")
    else:
        selected = [home] + [c for c in compare if c != home]
        trend = unemployment[unemployment["Municipality_Code"].isin(selected)
                             & unemployment["Year"].between(start_year, end_year)]
        st.plotly_chart(px.line(trend, x="Year", y="Unemployment_Rate", color="Municipality",
                                title="Unemployment rate, 18-64 year olds (%)"),
                        width="stretch")

        last_u = int(min(end_year, unemployment["Year"].max()))
        if last_u > start_year:
            g = calculate_population_growth(population, start_year, last_u)
            u = unemployment[unemployment["Year"] == last_u][["Municipality_Code", "Unemployment_Rate"]]
            both = g.merge(u, on="Municipality_Code")
            both["Highlight"] = both["Municipality_Code"].isin(selected).map(
                {True: "Selected", False: "Other"})
            r = correlation(both, "Growth_Percentage", "Unemployment_Rate")
            fig = px.scatter(both, x="Growth_Percentage", y="Unemployment_Rate",
                             color="Highlight", hover_name="Municipality",
                             size="Population_end", size_max=40,
                             title=f"Population growth {start_year}-{last_u} vs unemployment {last_u} "
                                   f"(correlation r = {r})")
            st.plotly_chart(fig, width="stretch")
            st.caption("Correlation shows association, not cause and effect.")

# ---------------- Data ----------------
with tabs[4]:
    view = data[data["Year"].between(start_year, end_year)]
    st.dataframe(view, hide_index=True, width="stretch")
    st.download_button("Download as CSV", view.to_csv(index=False).encode("utf-8"),
                       "finland_regional_data.csv", "text/csv")
