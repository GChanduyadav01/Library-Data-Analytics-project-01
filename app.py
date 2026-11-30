import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ─────────────────────────────────────────────
# THEME PALETTE  (from Library_Analytics_Theme.json)
# ─────────────────────────────────────────────
COLORS = ["#1F4E79", "#00A6A6", "#5B9BD5", "#70AD47", "#ED7D31", "#8064A2", "#A5A5A5"]
ACCENT   = "#00A6A6"
DARK     = "#1F4E79"
BORDER   = "#E2E8F0"
BG_CARD  = "#FFFFFF"
BG_PAGE  = "#F5F7FA"
TEXT     = "#243447"
MUTED    = "#57606a"

PLOTLY_LAYOUT = dict(
    paper_bgcolor=BG_CARD,
    plot_bgcolor=BG_PAGE,
    font=dict(family="Segoe UI, sans-serif", color=TEXT, size=12),
    margin=dict(l=20, r=20, t=40, b=20),
    colorway=COLORS,
)

# ─────────────────────────────────────────────
# DATA LOADING & MEASURES  (DAX → Python)
# ─────────────────────────────────────────────
DATA_PATH = Path(r"C:\Users\G Chandu\Downloads\Library_PowerBI_Starter_Package\Library_Circulation_Data.xlsx")

@st.cache_data(show_spinner="Loading circulation data…")
def load_data():
    df = pd.read_excel(DATA_PATH, sheet_name="Circulation_Data", engine="openpyxl")

    # Date columns (stored as Excel serial numbers → parsed by openpyxl already as datetime)
    for col in ["Checkout_Date", "Due_Date", "Return_Date", "Member_Join_Date"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Derived columns matching DAX calculated columns
    def age_group(age):
        if pd.isna(age):   return "Unknown"
        if age < 18:       return "Under 18"
        if age <= 25:      return "18–25"
        if age <= 35:      return "26–35"
        if age <= 50:      return "36–50"
        return "51+"

    df["Member_Age_Group"] = df["Member_Age"].apply(age_group)
    df["Checkout_Month"]   = df["Checkout_Date"].dt.strftime("%b %Y")
    df["Checkout_Month_Sort"] = (
        df["Checkout_Date"].dt.year * 100 + df["Checkout_Date"].dt.month
    )
    df["Checkout_Weekday"] = df["Checkout_Date"].dt.day_name()
    df["Checkout_Year"]    = df["Checkout_Date"].dt.year.astype("Int64")
    df["Checkout_Hour"]    = df["Checkout_Date"].dt.hour.fillna(-1).astype("Int64")

    # Drop PII columns from working copy
    df = df.drop(columns=["Member_Name", "Member_Email"], errors="ignore")
    return df


def measures(df):
    """Return all DAX-equivalent scalar measures for the given (filtered) dataframe."""
    return {
        "Total Book Borrowings":            len(df),
        "Unique Books":                     df["ISBN"].nunique(),
        "Unique Authors":                   df["Author"].nunique(),
        "Unique Members":                   df["Member_ID"].nunique(),
        "Unique Book Copies":               df["Book_Copy_ID"].nunique(),
        "Currently Checked Out":            (df["Loan_Status"] == "Checked Out").sum(),
        "Returned Books":                   (df["Loan_Status"] == "Returned").sum(),
        "Overdue Transactions":             (df["Loan_Status"] == "Overdue").sum(),
        "Lost Transactions":                (df["Loan_Status"] == "Lost").sum(),
        "Total Fine Amount":                df["Fine_Amount_USD"].sum(),
        "Unpaid Fine Amount":               df.loc[df["Fine_Paid"] == "No", "Fine_Amount_USD"].sum(),
        "Paid Fine Amount":                 df.loc[df["Fine_Paid"] == "Yes", "Fine_Amount_USD"].sum(),
        "Average Days Borrowed":            df["Days_Borrowed"].mean(),
        "Average Member Rating":            df["Member_Rating_1_to_5"].mean(),
        "Total Renewals":                   df["Renewals_Count"].sum(),
    }


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def metric_card(label, value, fmt="{:,}", delta=None):
    if isinstance(value, float):
        fmt_val = f"${value:,.2f}" if "Fine" in label or "Amount" in label else f"{value:,.2f}"
    else:
        fmt_val = f"{int(value):,}"
    st.metric(label=label, value=fmt_val, delta=delta)


def apply_plotly_theme(fig):
    fig.update_layout(**PLOTLY_LAYOUT)
    return fig


WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
AGE_ORDER     = ["Under 18", "18–25", "26–35", "36–50", "51+", "Unknown"]


# ─────────────────────────────────────────────
# PAGE BUILDER FUNCTIONS
# ─────────────────────────────────────────────

def page_overview(df):
    st.header("📚 Library Overview")
    m = measures(df)

    # KPI row 1
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: st.metric("Total Borrowings",    f"{m['Total Book Borrowings']:,}")
    with c2: st.metric("Unique Books",        f"{m['Unique Books']:,}")
    with c3: st.metric("Unique Members",      f"{m['Unique Members']:,}")
    with c4: st.metric("Checked Out",         f"{m['Currently Checked Out']:,}")
    with c5: st.metric("Overdue",             f"{m['Overdue Transactions']:,}")
    with c6: st.metric("Total Fines",         f"${m['Total Fine Amount']:,.2f}")

    st.markdown("---")
    left, right = st.columns(2)

    # Loan status donut
    with left:
        st.subheader("Loan Status Distribution")
        status_counts = df["Loan_Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig = px.pie(status_counts, names="Status", values="Count",
                     hole=0.45, color_discrete_sequence=COLORS)
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Monthly borrowings line
    with right:
        st.subheader("Monthly Borrowings")
        monthly = (
            df.groupby(["Checkout_Month_Sort", "Checkout_Month"])
              .size().reset_index(name="Borrowings")
              .sort_values("Checkout_Month_Sort")
        )
        fig = px.line(monthly, x="Checkout_Month", y="Borrowings",
                      markers=True, color_discrete_sequence=[ACCENT])
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    left2, right2 = st.columns(2)

    # Branch borrowings bar
    with left2:
        st.subheader("Borrowings by Branch")
        branch = df["Branch_Name"].value_counts().reset_index()
        branch.columns = ["Branch", "Borrowings"]
        fig = px.bar(branch, x="Borrowings", y="Branch", orientation="h",
                     color_discrete_sequence=[DARK])
        fig.update_layout(yaxis_title="")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Genre demand bar
    with right2:
        st.subheader("Genre Demand")
        genre = df["Genre"].value_counts().reset_index()
        genre.columns = ["Genre", "Borrowings"]
        fig = px.bar(genre, x="Genre", y="Borrowings",
                     color_discrete_sequence=COLORS)
        fig.update_xaxes(tickangle=30)
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Checkout channel donut (full width-ish)
    col_ch, _ = st.columns([1, 1])
    with col_ch:
        st.subheader("Checkout Channel")
        ch = df["Checkout_Channel"].value_counts().reset_index()
        ch.columns = ["Channel", "Count"]
        fig = px.pie(ch, names="Channel", values="Count",
                     hole=0.45, color_discrete_sequence=COLORS)
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)


def page_book_popularity(df):
    st.header("📖 Book Popularity")

    left, right = st.columns(2)

    # Top 10 Titles
    with left:
        st.subheader("Top 10 Book Titles")
        top10 = (
            df.groupby("Book_Title").size().reset_index(name="Borrowings")
              .nlargest(10, "Borrowings").sort_values("Borrowings")
        )
        fig = px.bar(top10, x="Borrowings", y="Book_Title", orientation="h",
                     color_discrete_sequence=[ACCENT])
        fig.update_layout(yaxis_title="")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Top 10 Authors
    with right:
        st.subheader("Top 10 Authors")
        top_auth = (
            df.groupby("Author").size().reset_index(name="Borrowings")
              .nlargest(10, "Borrowings").sort_values("Borrowings")
        )
        fig = px.bar(top_auth, x="Borrowings", y="Author", orientation="h",
                     color_discrete_sequence=[DARK])
        fig.update_layout(yaxis_title="")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    left2, right2 = st.columns(2)

    # Borrowings by Genre
    with left2:
        st.subheader("Borrowings by Genre")
        genre = df["Genre"].value_counts().reset_index()
        genre.columns = ["Genre", "Borrowings"]
        fig = px.bar(genre, x="Genre", y="Borrowings",
                     color_discrete_sequence=COLORS)
        fig.update_xaxes(tickangle=30)
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Bottom 10 Titles
    with right2:
        st.subheader("Bottom 10 Book Titles")
        bot10 = (
            df.groupby("Book_Title").size().reset_index(name="Borrowings")
              .nsmallest(10, "Borrowings").sort_values("Borrowings", ascending=False)
        )
        fig = px.bar(bot10, x="Borrowings", y="Book_Title", orientation="h",
                     color_discrete_sequence=["#A5A5A5"])
        fig.update_layout(yaxis_title="")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Renewals by Title
    st.subheader("Renewals by Book Title")
    renewals = (
        df.groupby("Book_Title")["Renewals_Count"].sum().reset_index()
          .nlargest(15, "Renewals_Count").sort_values("Renewals_Count")
    )
    fig = px.bar(renewals, x="Renewals_Count", y="Book_Title", orientation="h",
                 color_discrete_sequence=["#8064A2"])
    fig.update_layout(yaxis_title="", xaxis_title="Total Renewals")
    st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Detail table
    st.subheader("Book Title Detail Table")
    tbl = (
        df.groupby(["Book_Title", "Author", "Genre"]).agg(
            Borrowings=("Transaction_ID", "count"),
            Copies=("Book_Copy_ID", "nunique"),
            Renewals=("Renewals_Count", "sum"),
            Avg_Rating=("Member_Rating_1_to_5", "mean"),
        ).reset_index()
        .sort_values("Borrowings", ascending=False)
    )
    tbl["Avg_Rating"] = tbl["Avg_Rating"].round(2)
    tbl["Borrowings_Per_Copy"] = (tbl["Borrowings"] / tbl["Copies"]).round(2)
    st.dataframe(tbl, use_container_width=True, hide_index=True)


def page_borrowing_trends(df):
    st.header("📈 Borrowing Trends")

    left, right = st.columns(2)

    # Monthly line
    with left:
        st.subheader("Borrowings by Month")
        monthly = (
            df.groupby(["Checkout_Month_Sort", "Checkout_Month"])
              .size().reset_index(name="Borrowings")
              .sort_values("Checkout_Month_Sort")
        )
        fig = px.line(monthly, x="Checkout_Month", y="Borrowings",
                      markers=True, color_discrete_sequence=[ACCENT])
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Yearly column
    with right:
        st.subheader("Borrowings by Year")
        yearly = df.groupby("Checkout_Year").size().reset_index(name="Borrowings")
        fig = px.bar(yearly, x="Checkout_Year", y="Borrowings",
                     color_discrete_sequence=[DARK])
        fig.update_xaxes(type="category")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    left2, right2 = st.columns(2)

    # Weekday bar
    with left2:
        st.subheader("Borrowings by Day of Week")
        weekday = df["Checkout_Weekday"].value_counts().reindex(WEEKDAY_ORDER).reset_index()
        weekday.columns = ["Weekday", "Borrowings"]
        fig = px.bar(weekday, x="Weekday", y="Borrowings",
                     color_discrete_sequence=["#5B9BD5"])
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Checkout hour column
    with right2:
        st.subheader("Borrowings by Checkout Hour")
        hour_df = df[df["Checkout_Hour"] >= 0]
        hour = hour_df["Checkout_Hour"].value_counts().sort_index().reset_index()
        hour.columns = ["Hour", "Borrowings"]
        fig = px.bar(hour, x="Hour", y="Borrowings",
                     color_discrete_sequence=["#ED7D31"])
        fig.update_xaxes(title="Hour of Day (24h)")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Checkout channel donut
    col_ch, _ = st.columns([1, 1])
    with col_ch:
        st.subheader("Checkout Channel Split")
        ch = df["Checkout_Channel"].value_counts().reset_index()
        ch.columns = ["Channel", "Count"]
        fig = px.pie(ch, names="Channel", values="Count",
                     hole=0.45, color_discrete_sequence=COLORS)
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)


def page_overdue_fines(df):
    st.header("⚠️ Overdue & Fines")
    m = measures(df)

    c1, c2, c3 = st.columns(3)
    with c1: st.metric("Total Fine Amount",  f"${m['Total Fine Amount']:,.2f}")
    with c2: st.metric("Paid Fine Amount",   f"${m['Paid Fine Amount']:,.2f}")
    with c3: st.metric("Unpaid Fine Amount", f"${m['Unpaid Fine Amount']:,.2f}")

    st.markdown("---")
    left, right = st.columns(2)

    # Loan status distribution
    with left:
        st.subheader("Loan Status Distribution")
        status = df["Loan_Status"].value_counts().reset_index()
        status.columns = ["Status", "Count"]
        fig = px.bar(status, x="Status", y="Count",
                     color="Status", color_discrete_sequence=COLORS)
        fig.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Overdue transactions by branch
    with right:
        st.subheader("Overdue Transactions by Branch")
        overdue_br = (
            df[df["Loan_Status"] == "Overdue"]
            .groupby("Branch_Name").size().reset_index(name="Overdue")
            .sort_values("Overdue", ascending=False)
        )
        fig = px.bar(overdue_br, x="Branch_Name", y="Overdue",
                     color_discrete_sequence=["#ED7D31"])
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    left2, right2 = st.columns(2)

    # Fine amount by month
    with left2:
        st.subheader("Fine Amount by Month")
        fine_monthly = (
            df.groupby(["Checkout_Month_Sort", "Checkout_Month"])["Fine_Amount_USD"]
              .sum().reset_index().sort_values("Checkout_Month_Sort")
        )
        fig = px.bar(fine_monthly, x="Checkout_Month", y="Fine_Amount_USD",
                     color_discrete_sequence=["#8064A2"])
        fig.update_xaxes(tickangle=45)
        fig.update_layout(yaxis_title="Fine Amount (USD)")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Fine_Paid distribution
    with right2:
        st.subheader("Fine Paid Distribution")
        fp = df["Fine_Paid"].fillna("N/A").value_counts().reset_index()
        fp.columns = ["Fine_Paid", "Count"]
        fig = px.pie(fp, names="Fine_Paid", values="Count",
                     hole=0.45, color_discrete_sequence=COLORS)
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Days Overdue distribution
    st.subheader("Days Overdue Distribution")
    overdue_data = df[df["Days_Overdue"] > 0]["Days_Overdue"]
    fig = px.histogram(overdue_data, nbins=40,
                       color_discrete_sequence=[ACCENT],
                       labels={"value": "Days Overdue"})
    fig.update_layout(xaxis_title="Days Overdue", yaxis_title="Count")
    st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Fine detail table
    st.subheader("Fine Detail Table")
    fine_tbl = (
        df[df["Fine_Amount_USD"] > 0][
            ["Transaction_ID", "Checkout_Date", "Loan_Status", "Branch_Name",
             "Book_Title", "Days_Overdue", "Fine_Amount_USD", "Fine_Paid"]
        ].sort_values("Fine_Amount_USD", ascending=False)
    )
    st.dataframe(fine_tbl, use_container_width=True, hide_index=True)


def page_branch_performance(df):
    st.header("🏢 Branch Performance")
    left, right = st.columns(2)

    # Borrowings by branch
    with left:
        st.subheader("Borrowings by Branch")
        br = df["Branch_Name"].value_counts().reset_index()
        br.columns = ["Branch", "Borrowings"]
        fig = px.bar(br, x="Branch", y="Borrowings",
                     color_discrete_sequence=[DARK])
        fig.update_xaxes(tickangle=20)
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Fine amount by branch
    with right:
        st.subheader("Fine Amount by Branch")
        fine_br = (
            df.groupby("Branch_Name")["Fine_Amount_USD"].sum()
              .reset_index().sort_values("Fine_Amount_USD", ascending=False)
        )
        fig = px.bar(fine_br, x="Branch_Name", y="Fine_Amount_USD",
                     color_discrete_sequence=["#ED7D31"])
        fig.update_xaxes(tickangle=20)
        fig.update_layout(yaxis_title="Fine Amount (USD)")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Genre by branch stacked bar
    st.subheader("Genre Demand by Branch")
    genre_br = (
        df.groupby(["Branch_Name", "Genre"]).size().reset_index(name="Borrowings")
    )
    fig = px.bar(genre_br, x="Branch_Name", y="Borrowings", color="Genre",
                 barmode="stack", color_discrete_sequence=COLORS)
    fig.update_xaxes(tickangle=20)
    st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Loan status by branch stacked column
    st.subheader("Loan Status by Branch")
    status_br = (
        df.groupby(["Branch_Name", "Loan_Status"]).size().reset_index(name="Count")
    )
    fig = px.bar(status_br, x="Branch_Name", y="Count", color="Loan_Status",
                 barmode="stack", color_discrete_sequence=COLORS)
    fig.update_xaxes(tickangle=20)
    st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Branch comparison matrix
    st.subheader("Branch Comparison Matrix")
    matrix = df.groupby("Branch_Name").agg(
        Borrowings=("Transaction_ID", "count"),
        Unique_Books=("ISBN", "nunique"),
        Unique_Members=("Member_ID", "nunique"),
        Total_Fines=("Fine_Amount_USD", "sum"),
        Avg_Days_Borrowed=("Days_Borrowed", "mean"),
        Overdue=("Loan_Status", lambda x: (x == "Overdue").sum()),
    ).reset_index()
    matrix["Total_Fines"] = matrix["Total_Fines"].round(2)
    matrix["Avg_Days_Borrowed"] = matrix["Avg_Days_Borrowed"].round(1)
    st.dataframe(matrix, use_container_width=True, hide_index=True)


def page_member_behaviour(df):
    st.header("👥 Member Behaviour")
    m = measures(df)

    c1, c2, c3 = st.columns(3)
    with c1: st.metric("Unique Members",       f"{m['Unique Members']:,}")
    with c2: st.metric("Avg Member Rating",    f"{m['Average Member Rating']:.2f} / 5")
    with c3: st.metric("Total Renewals",       f"{m['Total Renewals']:,}")

    st.markdown("---")
    left, right = st.columns(2)

    # Borrowings by Membership Tier
    with left:
        st.subheader("Borrowings by Membership Tier")
        tier = df["Membership_Tier"].value_counts().reset_index()
        tier.columns = ["Tier", "Borrowings"]
        fig = px.bar(tier, x="Tier", y="Borrowings",
                     color_discrete_sequence=COLORS)
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Borrowings by Age Group
    with right:
        st.subheader("Borrowings by Member Age Group")
        age = (
            df["Member_Age_Group"].value_counts()
              .reindex(AGE_ORDER, fill_value=0)
              .reset_index()
        )
        age.columns = ["Age Group", "Borrowings"]
        fig = px.bar(age, x="Age Group", y="Borrowings",
                     color_discrete_sequence=[ACCENT])
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    left2, right2 = st.columns(2)

    # Rating distribution
    with left2:
        st.subheader("Member Rating Distribution")
        rating = df["Member_Rating_1_to_5"].dropna().value_counts().sort_index().reset_index()
        rating.columns = ["Rating", "Count"]
        fig = px.bar(rating, x="Rating", y="Count",
                     color_discrete_sequence=[DARK])
        fig.update_xaxes(type="category")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Membership tier pie
    with right2:
        st.subheader("Membership Tier Distribution")
        tier_pie = df["Membership_Tier"].value_counts().reset_index()
        tier_pie.columns = ["Tier", "Count"]
        fig = px.pie(tier_pie, names="Tier", values="Count",
                     hole=0.45, color_discrete_sequence=COLORS)
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)

    # Borrowings by gender
    st.subheader("Borrowings by Member Gender")
    gender = df["Member_Gender"].value_counts().reset_index()
    gender.columns = ["Gender", "Borrowings"]
    fig = px.bar(gender, x="Gender", y="Borrowings",
                 color_discrete_sequence=COLORS)
    st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)


# ─────────────────────────────────────────────
# APP LAYOUT
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Library Data Analytics",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS – blue/teal theme
st.markdown(
    f"""
    <style>
    /* Page background */
    .stApp {{ background-color: {BG_PAGE}; }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: {DARK};
    }}
    [data-testid="stSidebar"] * {{
        color: #FFFFFF !important;
    }}
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMultiSelect label {{
        color: #FFFFFF !important;
    }}

    /* Metric cards */
    [data-testid="metric-container"] {{
        background-color: {BG_CARD};
        border: 1px solid {BORDER};
        border-radius: 8px;
        padding: 12px 16px;
    }}
    [data-testid="metric-container"] [data-testid="stMetricValue"] {{
        color: {DARK};
        font-size: 1.5rem;
        font-weight: 700;
    }}
    [data-testid="metric-container"] [data-testid="stMetricLabel"] {{
        color: {MUTED};
        font-size: 0.8rem;
    }}

    /* Headings */
    h1, h2, h3 {{ color: {TEXT}; }}

    /* Divider */
    hr {{ border-color: {BORDER}; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Load data ──
df_raw = load_data()

# ── Sidebar: branding + slicers ──
with st.sidebar:
    st.image(
        "https://img.icons8.com/fluency/96/000000/book-shelf.png",
        width=60,
    ) if False else None   # icon placeholder; skip external image
    st.markdown(
        f"<h2 style='color:#FFFFFF;margin-top:0'>📚 Library Analytics</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='color:#A0C4D8;font-size:0.78rem'>1,500 transactions · Jan 2024 – Nov 2026</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # Date range
    min_dt = df_raw["Checkout_Date"].min().date()
    max_dt = df_raw["Checkout_Date"].max().date()
    date_range = st.date_input(
        "Checkout Date Range",
        value=(min_dt, max_dt),
        min_value=min_dt,
        max_value=max_dt,
    )

    # Categorical slicers
    branches   = st.multiselect("Branch",           sorted(df_raw["Branch_Name"].dropna().unique()))
    genres     = st.multiselect("Genre",            sorted(df_raw["Genre"].dropna().unique()))
    authors    = st.multiselect("Author",           sorted(df_raw["Author"].dropna().unique()))
    statuses   = st.multiselect("Loan Status",      sorted(df_raw["Loan_Status"].dropna().unique()))
    channels   = st.multiselect("Checkout Channel", sorted(df_raw["Checkout_Channel"].dropna().unique()))
    tiers      = st.multiselect("Membership Tier",  sorted(df_raw["Membership_Tier"].dropna().unique()))

    st.markdown("---")
    st.caption("⚠️ 2026 is a partial year (through Nov 20). Do not compare directly to full years.")

# ── Apply filters ──
df = df_raw.copy()

if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    df = df[df["Checkout_Date"].between(start, end)]

if branches:  df = df[df["Branch_Name"].isin(branches)]
if genres:    df = df[df["Genre"].isin(genres)]
if authors:   df = df[df["Author"].isin(authors)]
if statuses:  df = df[df["Loan_Status"].isin(statuses)]
if channels:  df = df[df["Checkout_Channel"].isin(channels)]
if tiers:     df = df[df["Membership_Tier"].isin(tiers)]

if df.empty:
    st.warning("No data matches the current filters. Please adjust the slicers.")
    st.stop()

# ── Page navigation ──
pages = {
    "📊 Library Overview":    page_overview,
    "📖 Book Popularity":     page_book_popularity,
    "📈 Borrowing Trends":    page_borrowing_trends,
    "⚠️ Overdue & Fines":     page_overdue_fines,
    "🏢 Branch Performance":  page_branch_performance,
    "👥 Member Behaviour":    page_member_behaviour,
}

with st.sidebar:
    st.markdown("### Navigation")
    selected_page = st.radio("Go to", list(pages.keys()), label_visibility="collapsed")

# ── Render selected page ──
pages[selected_page](df)
