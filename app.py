[credentials]
username = "admin"
password = "festival123"
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# PAGE CONFIG
st.set_page_config(
    page_title="Festival & Tourism Impact Analytics",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# PROFESSIONAL DESIGN
st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
h1, h2, h3 {
    color: #17365d;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e1e8f0;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.stButton button {
    border-radius: 8px;
    font-weight: 600;
}
.login-box {
    background: white;
    padding: 35px;
    border-radius: 15px;
    border: 1px solid #e1e8f0;
}
</style>
""", unsafe_allow_html=True)


# MANAGEMENT LOGIN
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.markdown("<br><br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])

    with center:
        st.markdown(
            "<h1 style='text-align:center;'>🇮🇳 Management Login</h1>",
            unsafe_allow_html=True
        )
        st.markdown(
            "<p style='text-align:center;color:gray;'>"
            "Festival & Tourism Impact Analytics Dashboard"
            "</p>",
            unsafe_allow_html=True
        )

        st.markdown('<div class="login-box">', unsafe_allow_html=True)

        with st.form("management_login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        st.markdown('</div>', unsafe_allow_html=True)

        if submitted:
            try:
                correct_username = st.secrets["auth"]["username"]
                correct_password = st.secrets["auth"]["password"]

                if (
                    username == correct_username
                    and password == correct_password
                ):
                    st.session_state.logged_in = True
                    st.rerun()
                else:
                    st.error("Incorrect username or password.")

            except Exception:
                st.error(
                    "Login configuration missing. "
                    "Please configure Streamlit Secrets."
                )

    st.stop()


# DASHBOARD HEADER
st.title("🇮🇳 Festival & Event Impact Analytics")
st.caption(
    "INDIA • TOURISM ANALYTICS • 2023–2025"
)

st.info(
    "Dataset notice: This portfolio project uses synthetic, "
    "simulated data for demonstration. "
    "It is not official government or industry statistics."
)


# LOAD DATA
@st.cache_data
def load_data():
    p = Path(__file__).parent / "festival_tourism_synthetic.csv"

    d = pd.read_csv(
        p,
        parse_dates=[
            "Date",
            "Festival_Start_Date",
            "Festival_End_Date"
        ]
    )

    d["Total_Revenue"] = (
        d["Hotel_Revenue"]
        + d["Restaurant_Revenue"]
        + d["Local_Business_Revenue"]
        + d["Transport_Revenue"]
    )

    return d


df = load_data()


# SIDEBAR
with st.sidebar:

    st.title("🇮🇳 Tourism Analytics")
    st.caption("Management Dashboard")
    st.divider()

    if st.button("Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

    st.divider()

    st.header("Dashboard Filters")

    years = st.multiselect(
        "Year",
        sorted(df.Year.unique()),
        default=sorted(df.Year.unique())
    )

    states = st.multiselect(
        "State",
        sorted(df.State.unique()),
        default=sorted(df.State.unique())
    )

    festivals = st.multiselect(
        "Festival",
        sorted(df.Festival.unique()),
        default=sorted(df.Festival.unique())
    )

    cities = st.multiselect(
        "City",
        sorted(df.City.unique()),
        default=sorted(df.City.unique())
    )

    st.divider()

    page = st.radio(
        "Dashboard Pages",
        [
            "Tourism Overview",
            "Festival Impact Analysis",
            "Economic Impact"
        ]
    )


# FILTER DATA
f = df[
    df.Year.isin(years)
    & df.State.isin(states)
    & df.Festival.isin(festivals)
    & df.City.isin(cities)
].copy()

if f.empty:
    st.warning("No data matches your selected filters.")
    st.stop()


# COMMON KPIs
def money(x):
    return f"₹{x/1e7:,.1f} Cr"


total_tourists = f.Tourist_Arrivals.sum()
avg_occ = f.Hotel_Occupancy.mean()
revenue = f.Total_Revenue.sum()

foreign_share = (
    f.Foreign_Tourists.sum()
    / max(1, total_tourists)
    * 100
)


# PAGE 1: TOURISM OVERVIEW
if page == "Tourism Overview":

    st.header("📊 Tourism Overview")

    a, b, c, d = st.columns(4)

    a.metric("Total Tourist Arrivals", f"{total_tourists:,.0f}")
    b.metric("Hotel Occupancy", f"{avg_occ:.1f}%")
    c.metric("Tourism Revenue", money(revenue))
    d.metric("Foreign Tourist Share", f"{foreign_share:.1f}%")

    st.divider()

    x, y = st.columns(2)

    monthly = (
        f.groupby("Month", as_index=False)
        .Tourist_Arrivals.sum()
    )

    x.plotly_chart(
        px.bar(
            monthly,
            x="Month",
            y="Tourist_Arrivals",
            title="Monthly Tourist Arrivals",
            color_discrete_sequence=["#1672CE"]
        ),
        width="stretch"
    )

    state = (
        f.groupby("State", as_index=False)
        .Tourist_Arrivals.sum()
        .sort_values("Tourist_Arrivals", ascending=False)
    )

    y.plotly_chart(
        px.bar(
            state,
            x="Tourist_Arrivals",
            y="State",
            orientation="h",
            title="Tourist Arrivals by State",
            color_discrete_sequence=["#1672CE"]
        ),
        width="stretch"
    )

    x, y = st.columns(2)

    fest = (
        f.groupby("Festival", as_index=False)
        .Tourist_Arrivals.sum()
        .sort_values("Tourist_Arrivals", ascending=False)
        .head(10)
    )

    x.plotly_chart(
        px.bar(
            fest,
            x="Festival",
            y="Tourist_Arrivals",
            title="Top Festivals by Tourist Arrivals",
            color_discrete_sequence=["#1672CE"]
        ),
        width="stretch"
    )

    mix = pd.DataFrame({
        "Tourist Type": ["Domestic", "Foreign"],
        "Arrivals": [
            f.Domestic_Tourists.sum(),
            f.Foreign_Tourists.sum()
        ]
    })

    y.plotly_chart(
        px.pie(
            mix,
            names="Tourist Type",
            values="Arrivals",
            title="Domestic vs Foreign Tourists"
        ),
        width="stretch"
    )


# PAGE 2: FESTIVAL IMPACT ANALYSIS
elif page == "Festival Impact Analysis":

    st.header("🎉 Festival Impact Analysis")

    z = f[f.Days_From_Festival.between(-14, 14)].copy()

    z["Window"] = z.Days_From_Festival.apply(
        lambda v: "Before" if v < 0
        else ("During" if v <= 3 else "After")
    )

    if z.empty:
        st.warning("No festival-period data available.")
        st.stop()

    comp = (
        z.groupby(["Festival", "Window"], as_index=False)
        .agg(
            Avg_Daily_Tourists=("Tourist_Arrivals", "mean"),
            Avg_Occupancy=("Hotel_Occupancy", "mean"),
            Avg_Hotel_Revenue=("Hotel_Revenue", "mean")
        )
    )

    piv = comp.pivot(
        index="Festival",
        columns="Window",
        values="Avg_Daily_Tourists"
    )

    if "Before" in piv.columns and "During" in piv.columns:
        piv["Tourist_Growth_%"] = (
            (piv["During"] - piv["Before"])
            / piv["Before"].replace(0, float("nan"))
            * 100
        )

    growth = piv.reset_index().sort_values(
        "Tourist_Growth_%",
        ascending=False
    ) if "Tourist_Growth_%" in piv.columns else piv.reset_index()

    st.subheader("Before vs During vs After")

    st.dataframe(
        growth,
        width="stretch"
    )

    x, y = st.columns(2)

    x.plotly_chart(
        px.bar(
            comp,
            x="Festival",
            y="Avg_Daily_Tourists",
            color="Window",
            barmode="group",
            title="Festival Tourist Growth"
        ),
        width="stretch"
    )

    occ = (
        comp.groupby(["Festival", "Window"], as_index=False)
        .Avg_Occupancy.mean()
    )

    y.plotly_chart(
        px.line(
            occ,
            x="Festival",
            y="Avg_Occupancy",
            color="Window",
            markers=True,
            title="Hotel Occupancy Comparison"
        ),
        width="stretch"
    )

    st.subheader("Tourist Arrivals vs Hotel Occupancy")

    st.plotly_chart(
        px.scatter(
            z,
            x="Tourist_Arrivals",
            y="Hotel_Occupancy",
            color="Festival",
            size="Festival_Attendance",
            hover_data=["City", "Date"],
            title="Tourism Demand Relationship"
        ),
        width="stretch"
    )

    st.caption(
        "Demonstration window: Before = day -14 to -1; "
        "During = day 0 to +3; After = day +4 to +14."
    )


# PAGE 3: ECONOMIC IMPACT
else:

    st.header("💰 Economic Impact Analysis")

    rev_cols = [
        "Hotel_Revenue",
        "Restaurant_Revenue",
        "Transport_Revenue",
        "Local_Business_Revenue"
    ]

    rev = (
        f[rev_cols]
        .sum()
        .rename({
            "Hotel_Revenue": "Hotels",
            "Restaurant_Revenue": "Restaurants",
            "Transport_Revenue": "Transport",
            "Local_Business_Revenue": "Local Businesses"
        })
        .reset_index()
    )

    rev.columns = ["Sector", "Revenue"]

    x, y = st.columns(2)

    x.plotly_chart(
        px.pie(
            rev,
            names="Sector",
            values="Revenue",
            title="Revenue by Business Sector"
        ),
        width="stretch"
    )

    byfest = f.groupby(
        "Festival",
        as_index=False
    )[rev_cols].sum()

    byfest["Total_Revenue"] = byfest[rev_cols].sum(axis=1)

    y.plotly_chart(
        px.bar(
            byfest.sort_values("Total_Revenue", ascending=False),
            x="Festival",
            y="Total_Revenue",
            title="Economic Impact by Festival",
            color_discrete_sequence=["#1672CE"]
        ),
        width="stretch"
    )

    bycity = (
        f.groupby(["State", "City"], as_index=False)
        .Total_Revenue.sum()
        .sort_values("Total_Revenue", ascending=False)
    )

    st.plotly_chart(
        px.bar(
            bycity,
            x="City",
            y="Total_Revenue",
            color="State",
            title="Revenue by City and State"
        ),
        width="stretch"
    )

    st.subheader("📌 Business Planning Signals")

    peak = (
        f.groupby(["Festival", "City"], as_index=False)
        .agg(
            Peak_Occupancy=("Hotel_Occupancy", "max"),
            Avg_Tourists=("Tourist_Arrivals", "mean")
        )
    )

    peak["Planning_Flag"] = peak.Peak_Occupancy.apply(
        lambda v: "Capacity Pressure" if v >= 90
        else ("Monitor Demand" if v >= 80 else "Normal")
    )

    st.dataframe(
        peak.sort_values("Peak_Occupancy", ascending=False),
        width="stretch"
    )


# FOOTER
st.divider()

st.caption(
    "Festival & Event Impact Analytics | India | 2023–2025"
)

st.caption(
    "Analytical caution: Correlations and modeled revenue patterns "
    "are descriptive, not proof that festivals alone caused changes. "
    "Weather, holidays, capacity and other events may also influence demand."
)
