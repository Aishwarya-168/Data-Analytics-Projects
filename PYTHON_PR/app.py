"""
Bank Term Deposit Campaign Conversion Analysis — Streamlit Dashboard
Run with: streamlit run app.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from pathlib import Path

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Bank Marketing Campaign Analysis",
    page_icon="🏦",
    layout="wide",
)

css = (Path(__file__).parent / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

PROJECT_DIR = Path(__file__).parent
DATA_PATH = next(
    (
        path
        for path in (
            PROJECT_DIR / "data" / "bank-full.csv",
            PROJECT_DIR / "bank-full.csv",
        )
        if path.exists()
    ),
    PROJECT_DIR / "data" / "bank-full.csv",
)

AGE_BINS = [17, 30, 45, 60, 100]
AGE_LABELS = ["18-30", "31-45", "46-60", "60+"]

CAMPAIGN_BINS = [0, 1, 3, 6, 100]
CAMPAIGN_LABELS = ["1", "2-3", "4-6", "7+"]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    # The UCI file is semicolon-delimited. Fall back to comma if needed.
    try:
        df = pd.read_csv(path, sep=";")
        if df.shape[1] == 1:
            raise ValueError("wrong delimiter")
    except Exception:
        df = pd.read_csv(path, sep=",")

    df.columns = [c.strip().lower() for c in df.columns]
    df = df.replace("unknown", "others")

    df["y_flag"] = (df["y"].str.lower() == "yes").astype(int)

    df["age_group"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS)

    df["campaign_group"] = pd.cut(
        df["campaign"], bins=CAMPAIGN_BINS, labels=CAMPAIGN_LABELS
    )

    df["previously_contacted"] = np.where(df["pdays"] == -1, "Never", "Yes")

    # Keep month in calendar order rather than alphabetical
    month_order = [
        "jan", "feb", "mar", "apr", "may", "jun",
        "jul", "aug", "sep", "oct", "nov", "dec",
    ]
    df["month"] = pd.Categorical(
        df["month"].str.lower(), categories=month_order, ordered=True
    )

    return df


def conversion_rate(df: pd.DataFrame, group_col: str) -> pd.Series:
    return (
        df.groupby(group_col, observed=True)["y_flag"]
        .mean()
        .sort_values(ascending=False)
        * 100
    )


def bar_chart(series: pd.Series, title: str, xlabel: str, sort_index=False, horizontal=False):
    if sort_index:
        series = series.sort_index()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    fig.patch.set_facecolor("#081823")
    ax.set_facecolor("#0c1f30")
    if horizontal:
        ax.barh(series.index.astype(str), series.values, color="#8ecae6")
        ax.set_xlabel("Conversion rate (%)")
        ax.invert_yaxis()
    else:
        ax.bar(series.index.astype(str), series.values, color="#8ecae6")
        ax.set_ylabel("Conversion rate (%)")
        ax.set_xlabel(xlabel)
        plt.xticks(rotation=40, ha="right")
    ax.set_title(title, color="#edf6ff")
    ax.xaxis.label.set_color("#bcd3e6")
    ax.yaxis.label.set_color("#bcd3e6")
    ax.tick_params(axis='x', colors="#dfeaf5")
    ax.tick_params(axis='y', colors="#dfeaf5")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Load data (with friendly error if the file isn't there yet)
# ---------------------------------------------------------------------------
if not DATA_PATH.exists():
    st.title("🏦 Bank Term Deposit Campaign Analysis")
    st.error(
        f"Dataset not found at `{DATA_PATH}`.\n\n"
        "Download **bank-full.csv** from the UCI Bank Marketing dataset "
        "(https://archive.ics.uci.edu/dataset/222/bank+marketing) and place it "
        "inside the `data/` folder next to `app.py`, then rerun the app."
    )
    st.stop()

df = load_data(DATA_PATH)

# ---------------------------------------------------------------------------
# Page navigation
# ---------------------------------------------------------------------------
st.sidebar.markdown("### Workspace")
page = st.sidebar.radio(
    "Go to",
    ["Home", "Campaign analysis"],
    label_visibility="collapsed",
)

if page == "Home":
    st.markdown(
        """
        <section class="hero">
            <div class="hero-copy">
                <div class="eyebrow">Bank marketing / campaign intelligence</div>
                <h1>Make every campaign conversation count.</h1>
                <p>Start with the big picture, then move into the filtered analysis to understand who converts and where campaign effort pays off.</p>
            </div>
            <div class="hero-side">
                <span>DATASET STATUS</span>
                <strong>Ready to explore</strong>
                <span>UCI Bank Marketing dataset</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Campaign snapshot")
    home_k1, home_k2, home_k3, home_k4 = st.columns(4)
    home_k1.metric("Total clients", f"{len(df):,}")
    home_k2.metric("Subscriptions", f"{int(df['y_flag'].sum()):,}")
    home_k3.metric("Overall conversion", f"{df['y_flag'].mean() * 100:.1f}%")
    home_k4.metric("Average balance", f"€{df['balance'].mean():,.0f}")

    st.markdown(
        """
        <div class="campaign-note">
            <div class="title">Your analysis workspace is ready.</div>
            <div class="body">Choose <strong>Campaign analysis</strong> in the sidebar to open the filters, conversion trends, customer segments, campaign effectiveness, and downloadable data explorer.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
st.sidebar.header("Filters")

job_options = sorted(df["job"].unique())
selected_jobs = st.sidebar.multiselect("Role", job_options, default=job_options)

edu_options = sorted(df["education"].unique())
selected_edu = st.sidebar.multiselect("Education", edu_options, default=edu_options)

marital_options = sorted(df["marital"].unique())
selected_marital = st.sidebar.multiselect(
    "Marital status", marital_options, default=marital_options
)

age_range = st.sidebar.slider(
    "Age range", int(df["age"].min()), int(df["age"].max()),
    (int(df["age"].min()), int(df["age"].max())),
)

contact_options = sorted(df["contact"].unique())
selected_contact = st.sidebar.multiselect(
    "Contact channel", contact_options, default=contact_options
)

filtered = df[
    df["job"].isin(selected_jobs)
    & df["education"].isin(selected_edu)
    & df["marital"].isin(selected_marital)
    & df["contact"].isin(selected_contact)
    & df["age"].between(age_range[0], age_range[1])
]

st.sidebar.markdown("---")
st.sidebar.caption(f"{len(filtered):,} of {len(df):,} clients match the current filters")

# ---------------------------------------------------------------------------
# Header + KPIs
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <section class="hero">
        <div class="hero-copy">
            <div class="eyebrow">Bank marketing / campaign intelligence</div>
            <h1>Find the signals behind every conversation.</h1>
            <p>Explore who converts, when momentum builds, and where campaign effort pays off across the filtered audience.</p>
        </div>
        <div class="hero-side">
            <span>LIVE FILTERED VIEW</span>
            <strong>{len(filtered):,} clients</strong>
            <span>updating across all tabs</span>
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No clients match the current filter combination. Adjust the sidebar filters.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Clients contacted", f"{len(filtered):,}")
k2.metric("Conversions", f"{int(filtered['y_flag'].sum()):,}")
k3.metric("Conversion rate", f"{filtered['y_flag'].mean() * 100:.1f}%")
k4.metric("Avg. account balance", f"€{filtered['balance'].mean():,.0f}")

st.markdown("---")

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["Overview", "Segment Deep-Dive", "Campaign Effectiveness", "Data Explorer"]
)

# --- Tab 1: Overview ---------------------------------------------------
with tab1:
    col1, col2 = st.columns(2)

    with col1:
        monthly = conversion_rate(filtered, "month")
        fig, ax = plt.subplots(figsize=(6, 3.5))
        monthly_sorted = monthly.sort_index()
        ax.plot(monthly_sorted.index.astype(str), monthly_sorted.values, marker="o", color="#8ecae6")
        ax.set_title("Monthly conversion rate", color="#edf6ff")
        ax.set_ylabel("Conversion rate (%)", color="#bcd3e6")
        fig.patch.set_facecolor("#081823")
        ax.set_facecolor("#0c1f30")
        ax.tick_params(colors="#dfeaf5")
        plt.xticks(rotation=40, ha="right")
        fig.tight_layout()
        st.pyplot(fig)

    with col2:
        channel = conversion_rate(filtered, "contact")
        st.pyplot(bar_chart(channel, "Conversion rate by contact channel", "Channel"))

    col3, col4 = st.columns(2)
    with col3:
        job_conv = conversion_rate(filtered, "job")
        st.pyplot(bar_chart(job_conv, "Conversion rate by job", "", horizontal=True))
    with col4:
        edu_conv = conversion_rate(filtered, "education")
        st.pyplot(bar_chart(edu_conv, "Conversion rate by education", "Education"))

# --- Tab 2: Segment Deep-Dive -------------------------------------------
with tab2:
    col1, col2 = st.columns(2)

    with col1:
        age_conv = conversion_rate(filtered, "age_group")
        st.pyplot(bar_chart(age_conv, "Conversion rate by age group", "Age group", sort_index=True))

    with col2:
        loan_status = filtered.assign(
            loan_status=lambda d: np.where(
                (d["housing"] == "yes") | (d["loan"] == "yes"), "Has a loan", "No loan"
            )
        )
        loan_conv = conversion_rate(loan_status, "loan_status")
        st.pyplot(bar_chart(loan_conv, "Conversion rate by loan status", "Loan status"))

    st.subheader("Account balance by outcome")
    fig, ax = plt.subplots(figsize=(8, 3.5))
    data_to_plot = [
        filtered.loc[filtered["y"] == "no", "balance"],
        filtered.loc[filtered["y"] == "yes", "balance"],
    ]
    ax.boxplot(
        data_to_plot,
        tick_labels=["Did not subscribe", "Subscribed"],
        showfliers=False,
    )
    ax.set_ylabel("Balance (€)")
    ax.set_title("Balance distribution by subscription outcome (outliers hidden)")
    fig.tight_layout()
    st.pyplot(fig)

    st.subheader("Top converting job × month combinations")
    combo = (
        filtered.groupby(["job", "month"], observed=True)["y_flag"]
        .agg(["mean", "count"])
        .rename(columns={"mean": "conversion_rate", "count": "n_clients"})
    )
    combo = combo[combo["n_clients"] >= 20]  # ignore tiny, noisy groups
    combo["conversion_rate"] = (combo["conversion_rate"] * 100).round(1)
    combo = combo.sort_values("conversion_rate", ascending=False).head(10)
    st.dataframe(combo.reset_index(), use_container_width=True)

# --- Tab 3: Campaign Effectiveness --------------------------------------
with tab3:
    col1, col2 = st.columns(2)

    with col1:
        camp_conv = conversion_rate(filtered, "campaign_group")
        st.pyplot(
            bar_chart(camp_conv, "Conversion rate vs. number of contacts", "Contacts made", sort_index=True)
        )

    with col2:
        poutcome_conv = conversion_rate(filtered, "poutcome")
        st.pyplot(bar_chart(poutcome_conv, "Conversion rate by previous campaign outcome", "Previous outcome"))

    prev_contact_conv = conversion_rate(filtered, "previously_contacted")
    st.pyplot(
        bar_chart(
            prev_contact_conv,
            "Conversion rate: previously contacted vs. never",
            "Previously contacted",
        )
    )

# --- Tab 4: Data Explorer -------------------------------------------------
with tab4:
    st.subheader("Filtered raw data")
    st.dataframe(filtered.drop(columns=["y_flag"]), use_container_width=True)
    st.download_button(
        "Download filtered data as CSV",
        filtered.drop(columns=["y_flag"]).to_csv(index=False).encode("utf-8"),
        file_name="filtered_bank_marketing.csv",
        mime="text/csv",
    )