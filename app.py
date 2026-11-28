
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Festival Tourism Impact Analytics", page_icon="🇮🇳", layout="wide")
st.title("🇮🇳 Festival & Event Impact Analytics")
st.caption("Tourism demand • Hotel occupancy • Local economic activity | India, 2023–2025")
st.info("Dataset notice: This portfolio project uses synthetic, simulated data for demonstration. It is not official government or industry statistics.")

@st.cache_data
def load_data():
    p = Path(__file__).parent / "data" / "festival_tourism_synthetic.csv"
    d = pd.read_csv(p, parse_dates=["Date","Festival_Start_Date","Festival_End_Date"])
    d["Total_Revenue"] = d["Hotel_Revenue"] + d["Restaurant_Revenue"] + d["Local_Business_Revenue"] + d["Transport_Revenue"]
    d["Period"] = d["Days_From_Festival"].apply(lambda x: "Before" if -14 <= x <= -1 else ("During" if x >= 0 and x <= 14 else ("After" if 15 <= x <= 28 else "Baseline")))
    return d

df = load_data()
with st.sidebar:
    st.header("Dashboard filters")
    years = st.multiselect("Year", sorted(df.Year.unique()), default=sorted(df.Year.unique()))
    states = st.multiselect("State", sorted(df.State.unique()), default=sorted(df.State.unique()))
    festivals = st.multiselect("Festival", sorted(df.Festival.unique()), default=sorted(df.Festival.unique()))
    cities = st.multiselect("City", sorted(df.City.unique()), default=sorted(df.City.unique()))
    page = st.radio("Dashboard page", ["Tourism Overview","Festival Impact Analysis","Economic Impact"])

f = df[df.Year.isin(years) & df.State.isin(states) & df.Festival.isin(festivals) & df.City.isin(cities)].copy()
if f.empty:
    st.warning("No rows match these filters. Select at least one year, state, festival and city.")
    st.stop()

def money(x): return f"₹{x/1e7:,.1f} Cr"
total_tourists = f.Tourist_Arrivals.sum()
avg_occ = f.Hotel_Occupancy.mean()
revenue = f.Total_Revenue.sum()
foreign_share = f.Foreign_Tourists.sum()/max(1,total_tourists)*100

if page == "Tourism Overview":
    st.subheader("Tourism overview")
    a,b,c,d = st.columns(4)
    a.metric("Tourist arrivals", f"{total_tourists:,.0f}")
    b.metric("Average hotel occupancy", f"{avg_occ:.1f}%")
    c.metric("Total modeled revenue", money(revenue))
    d.metric("Foreign tourist share", f"{foreign_share:.1f}%")
    x,y = st.columns(2)
    monthly=f.groupby("Month",as_index=False).Tourist_Arrivals.sum()
    x.plotly_chart(px.bar(monthly,x="Month",y="Tourist_Arrivals",title="Tourist arrivals by month"),use_container_width=True)
    state=f.groupby("State",as_index=False).Tourist_Arrivals.sum().sort_values("Tourist_Arrivals",ascending=False)
    y.plotly_chart(px.bar(state,x="Tourist_Arrivals",y="State",orientation="h",title="Tourist arrivals by state"),use_container_width=True)
    x,y=st.columns(2)
    fest=f.groupby("Festival",as_index=False).Tourist_Arrivals.sum().sort_values("Tourist_Arrivals",ascending=False).head(10)
    x.plotly_chart(px.bar(fest,x="Festival",y="Tourist_Arrivals",title="Top festivals by tourist arrivals"),use_container_width=True)
    mix=pd.DataFrame({"Tourist type":["Domestic","Foreign"],"Arrivals":[f.Domestic_Tourists.sum(),f.Foreign_Tourists.sum()]})
    y.plotly_chart(px.pie(mix,names="Tourist type",values="Arrivals",title="Domestic vs foreign tourists"),use_container_width=True)

elif page == "Festival Impact Analysis":
    st.subheader("Festival impact analysis")
    # Use festival-relative windows; aggregate daily average per city/event/year to compare fairly.
    z=f[f.Days_From_Festival.between(-14,14)].copy()
    z["Window"]=z.Days_From_Festival.apply(lambda v:"Before" if v<0 else ("During" if v<=3 else "After"))
    comp=z.groupby(["Festival","Window"],as_index=False).agg(
        Avg_Daily_Tourists=("Tourist_Arrivals","mean"),Avg_Occupancy=("Hotel_Occupancy","mean"),
        Avg_Hotel_Revenue=("Hotel_Revenue","mean"))
    piv=comp.pivot(index="Festival",columns="Window",values="Avg_Daily_Tourists").fillna(0)
    if "Before" in piv and "During" in piv:
        piv["Tourist_Growth_%"]=(piv["During"]-piv["Before"])/piv["Before"].replace(0,pd.NA)*100
    else: piv["Tourist_Growth_%"]=0
    growth=piv.reset_index().sort_values("Tourist_Growth_%",ascending=False)
    st.dataframe(growth.style.format({"Before":"{:,.0f}","During":"{:,.0f}","After":"{:,.0f}","Tourist_Growth_%":"{:.1f}%"}),use_container_width=True)
    x,y=st.columns(2)
    x.plotly_chart(px.bar(comp,x="Festival",y="Avg_Daily_Tourists",color="Window",barmode="group",title="Before / during / after: daily tourist average"),use_container_width=True)
    occ=comp.groupby(["Festival","Window"],as_index=False).Avg_Occupancy.mean()
    y.plotly_chart(px.line(occ,x="Festival",y="Avg_Occupancy",color="Window",markers=True,title="Hotel occupancy by event window"),use_container_width=True)
    st.plotly_chart(px.scatter(z,x="Tourist_Arrivals",y="Hotel_Occupancy",color="Festival",size="Festival_Attendance",
                               hover_data=["City","Date"],title="Tourist arrivals vs hotel occupancy"),use_container_width=True)
    st.caption("For this demonstration, the during window is festival day 0 to day +3; before is day -14 to -1.")

else:
    st.subheader("Economic impact")
    rev_cols=["Hotel_Revenue","Restaurant_Revenue","Transport_Revenue","Local_Business_Revenue"]
    rev=f[rev_cols].sum().rename(index={"Hotel_Revenue":"Hotels","Restaurant_Revenue":"Restaurants","Transport_Revenue":"Transport","Local_Business_Revenue":"Local businesses"}).reset_index()
    rev.columns=["Sector","Revenue"]
    x,y=st.columns(2)
    x.plotly_chart(px.pie(rev,names="Sector",values="Revenue",title="Modeled revenue contribution"),use_container_width=True)
    byfest=f.groupby("Festival",as_index=False)[rev_cols].sum()
    byfest["Total_Revenue"]=byfest[rev_cols].sum(axis=1)
    y.plotly_chart(px.bar(byfest.sort_values("Total_Revenue",ascending=False),x="Festival",y="Total_Revenue",title="Total modeled revenue by festival"),use_container_width=True)
    bycity=f.groupby(["State","City"],as_index=False).Total_Revenue.sum().sort_values("Total_Revenue",ascending=False)
    st.plotly_chart(px.bar(bycity,x="City",y="Total_Revenue",color="State",title="Modeled revenue by city"),use_container_width=True)
    st.markdown("### Planning signals")
    peak=f.groupby(["Festival","City"],as_index=False).agg(Peak_Occupancy=("Hotel_Occupancy","max"),Avg_Tourists=("Tourist_Arrivals","mean"))
    peak["Planning_Flag"]=peak.Peak_Occupancy.apply(lambda v:"Capacity pressure" if v>=90 else ("Monitor demand" if v>=80 else "Normal"))
    st.dataframe(peak.sort_values("Peak_Occupancy",ascending=False),use_container_width=True)

st.divider()
st.caption("Analytical caution: correlations and modeled revenue patterns are descriptive, not proof that a festival alone caused the change. Weather, holidays, capacity and other events may also influence demand.")
