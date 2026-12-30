import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from calibration import stats_reliability, plot_reliability, plot_reliabilitybydevig

st.set_page_config(page_title="Football odds", layout="wide")

LEAGUES = {"D1": "Bundesliga", "E0": "Premier League", "F1": "Ligue 1",
           "I1": "Serie A", "SP1": "La Liga"}
BOOKS = {"Bet365": "B365", "Bet&Win": "BW"}

def load_data():
    df = pd.read_parquet("devig3.parquet")
    df["League"] = df["Div"].map(LEAGUES)
    return df

def favourite_bets(): # profit when betting 1 on the favourite every time (SQL query from notebook 4)
    conn = sqlite3.connect("football.db")
    result = pd.read_sql("""
        SELECT Book, COUNT(ID) AS Bets, ROUND(SUM(BetResult), 2) AS Profit, ROUND(100.0 * SUM(BetResult) / COUNT(ID), 2) AS "ROI, %"
        FROM (
            SELECT *, CASE WHEN Prediction = Outcome THEN Lead - 1 ELSE -1 END AS BetResult
            FROM (
                SELECT o.ID, o.Book, o.Odds AS Lead, o.Prediction, m.Outcome, ROW_NUMBER() OVER (PARTITION BY o.ID, o.Book ORDER BY o.Odds) AS rn
                FROM odds o
                JOIN matches m ON o.ID = m.ID
                WHERE o.Odds IS NOT NULL
            )
            WHERE rn = 1
        )
        GROUP BY Book
    """, conn)
    conn.close()
    return result

def show(fig):
    st.pyplot(fig)
    plt.close(fig)

# I put the EDA plots here, plots with actual findings from the project are imported from calibration.py
def plot_outcomes(df, leagues):
    rates = df.groupby("League")["Outcome"].value_counts(normalize=True)
    rates = rates.unstack()[["H", "D", "A"]]
    difference = (rates - rates.mean()).loc[leagues].sort_values("H")
    fig, ax = plt.subplots(figsize=(9, 5))
    difference.plot(kind="barh", width=0.8, ax=ax)
    ax.set_title("Outcome Distribution Deviation from Mean per League")
    ax.set_xlabel("Deviation from Five-League Mean")
    ax.set_ylabel("")
    ax.legend(["Home win", "Draw", "Away win"])
    show(fig)

def plot_rates(df):
    rates = df.groupby('Season')['Outcome'].value_counts(normalize=True).unstack()[['H', 'D', 'A']] * 100
    fig, ax = plt.subplots(figsize=(9, 5))
    ax = rates.plot(kind='line', marker='o', title='Outcome Rates per Season, %', ax=ax)
    ax.set_xticks(range(len(rates)))
    ax.set_xticklabels(rates.index, rotation=45, ha='right')
    ax.set_ylabel('Share of matches, %')
    ax.legend(['Home win', 'Draw', 'Away win'], title=None)
    show(fig)

def plot_margin_season(df):
    means = df.groupby("Season")[["B365Overround", "BWOverround"]].mean()
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(means.index, means["B365Overround"], label="B365")
    ax.plot(means.index, means["BWOverround"], label="BW")
    ax.set_title("Mean Overround Per Season, %")
    ax.set_ylabel("Overround, %")
    ax.tick_params(axis="x", rotation=60)
    ax.legend()
    show(fig)

def plot_margin_league(df):
    data = df.melt(id_vars="League", value_name="Overround", var_name="Book",
                   value_vars=["B365Overround", "BWOverround"])
    data["Book"] = data["Book"].str.removesuffix("Overround")
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=data, x="League", y="Overround", hue="Book", ax=ax)
    ax.set_title("Overround per League, %")
    ax.set_xlabel("")
    ax.set_ylabel("Overround, %")
    show(fig)

df = load_data()

st.sidebar.header("Filters")
bookmaker = st.sidebar.selectbox("Bookmaker", list(BOOKS))
book = BOOKS[bookmaker]
seasons = sorted(df["Season"].unique())
first, last = st.sidebar.select_slider("Seasons", seasons, value=(seasons[0], seasons[-1]))
leagues = st.sidebar.multiselect("Leagues", list(LEAGUES.values()), default=list(LEAGUES.values()))
if not leagues: # nothing chosen = show all (I got an error when tested)
    leagues = list(LEAGUES.values())
all_leagues = df[(df["Season"] >= first) & (df["Season"] <= last)]
df = all_leagues[all_leagues["League"].isin(leagues)]

st.title("Football odds")
st.write("This project compares bookmaker odds with real results in European leagues, using data from football-data.co.uk.")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Intro", "The general setting", "How bookmakers make money",
     "How accurate the odds are", "Removing the margin", "Three questions"])

with tab1:
    st.write("My analysis is a topic that is personally interesting to me, but not trivial or popularity-based. My goal is to share my knowledge and make interesting findings, this app is meant to show my thought process behind each visual finding I made in my research in an engaging format. More details are in the notebooks.")
    st.write("At the end I answer three questions. After reading, you should be able to answer them too:")
    st.write("1. Are the odds close to what really happens?")
    st.write("2. Do longshots (unlikely results) win less often than their odds suggest?")
    st.write("3. Does a better way of removing the margin make this bias smaller?")
    st.write("My plan is to create a story: the general setting -> how bookmakers make money -> how accurate their odds are -> removing the margin -> three questions")
    st.write("Further you will see the data analysis for your selection: ")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Matches", f"{len(df):,}")
    col2.metric("Bookmaker", bookmaker)
    col3.metric("Seasons", df["Season"].nunique())
    col4.metric("Leagues", df["League"].nunique()) 

with tab2:
    st.write("Before looking at opinions about each match result, we need to know how football matches usually end. The home team wins most often, which is called home advantage.")
    left, right = st.columns(2)
    with left:
        plot_outcomes(all_leagues, leagues)
    with right:
        plot_rates(df)
    left, right = st.columns(2)
    with left:
        if "La Liga" in leagues:
            st.write("Over all 20 seasons, La Liga has the most home wins and the fewest away wins, so home advantage is strongest there.")
        else:
            st.write("Add La Liga to see the league with the strongest home advantage.")
    with right:
        if "2020 - 2021" in list(df["Season"]):
            st.write("Home advantage dropped sharply in the COVID season (2020 - 2021).")
        else:
            st.write("Add the 2020 - 2021 season to see how COVID changed home advantage.")
    st.write("**About the data:** I cleaned and joined 100 files (5 leagues, 20 seasons). 9 matches had no Bet365 odds, so I removed them. 727 matches have no Bet&Win odds, so I skip them only for Bet&Win. Here are basic statistics of the odds for your selection:")
    st.dataframe(df[["B365H", "B365D", "B365A", "BWH", "BWD", "BWA"]].describe().round(2))
    st.write("Bookmakers have to include all of this + some profit for themselves in their odds.")
    
with tab3:
    st.write("When you try turning odds into probabilities and add them, you get more than 100%. This sum is called the overround. The part above 100% is the bookmaker's margin.")
    left, right = st.columns(2)
    with left:
        plot_margin_season(df)
    with right:
        plot_margin_league(df)
    left, right = st.columns(2)
    with left:
        st.write("Over all 20 seasons, margins fell. Bet365 cut them first, then Bet&Win.")
    with right:
        st.write("Over all 20 seasons, Bet365 has its lowest margins in the Premier League.")
    st.write("**What if you bet 1 on the favourite in every match?** Over all 20 seasons, you lose with both bookmakers:")
    st.dataframe(favourite_bets(), hide_index=True)

with tab4:
    st.write("If the odds are accurate, the points lie on the dashed line. This is called calibration. H - home win, D - draw, A - away win.")
    columns = st.columns(3)
    for column, outcome in zip(columns, ["H", "D", "A"]):
        stats = stats_reliability(df, outcome, book, "P")
        stats = stats[stats["n"] >= 50] # small bins are mostly luck so I remove them
        ax = plot_reliability(stats, outcome, book, "P")
        with column:
            show(ax.figure)
    st.write("The odds are close to what really happens.")
    st.write("What you see is only one of the ways to look at odds isolated from the margin.")

with tab5:
    st.write("There are different ways to remove the margin, which is called de-vigging. The closer a line is to zero, the smaller the bias. P - proportional (the simple way), OR - odds ratio, Shin - Shin's method, Power - Power method.")
    show(plot_reliabilitybydevig(df, book))
    st.write("The simple method has the most bias, mainly for strong home favourites.")
    st.write("So what can we conclude?")

with tab6:
    st.write("1. Are the odds close to what really happens?")
    if st.checkbox("Show answer 1"):
        st.write("*Yes, and draws are the hardest result to predict.*")
    st.write("2. Do longshots win less often than their odds suggest?")
    if st.checkbox("Show answer 2"):
        st.write("*Yes, slightly, when the margin is removed the simple way.*")
    st.write("3. Does a better method make this bias smaller?")
    if st.checkbox("Show answer 3"):
        st.write("*Yes. With the odds ratio, Shin and power methods, most of it disappears.*")
    st.write("So the bias comes mostly from how the margin is removed, not from the odds themselves.")