import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Customer 360 Dashboard", layout="wide")

crm = pd.read_csv("crm.csv")
support = pd.read_csv("support.csv")
emails = pd.read_csv("emails.csv")

df = crm.merge(support,on="Customer").merge(emails,on="Customer")

def assess(row):
    if row["Open_Tickets"] >= 3:
        return "High","Schedule executive support call"
    elif row["Open_Tickets"] >= 1:
        return "Medium","Follow up on open ticket"
    return "Low","Upsell / Relationship check-in"

risks=[]
actions=[]
for _,r in df.iterrows():
    risk,action=assess(r)
    risks.append(risk)
    actions.append(action)
df["Risk"]=risks
df["Next Best Action"]=actions

st.sidebar.title("📋 Customer 360")

st.sidebar.success("Customer Health Dashboard")

st.sidebar.markdown("---")

st.sidebar.write("### Quick Statistics")
st.sidebar.write(f"👥 Customers: {len(df)}")
st.sidebar.write(f"🎫 Open Tickets: {df['Open_Tickets'].sum()}")
st.sidebar.write(f"⚠ High Risk: {len(df[df['Risk']=='High'])}")

st.sidebar.markdown("---")
st.sidebar.info("Built for Volopay Growth Squad Assessment")

st.title("Customer 360 Dashboard")
total_customers = len(df)
high_risk = len(df[df["Risk"]=="High"])
total_tickets = df["Open_Tickets"].sum()
healthy = len(df[df["Risk"]=="Low"])

c1, c2, c3, c4 = st.columns(4)

c1.metric("👥 Total Customers", total_customers)
c2.metric("⚠ High Risk", high_risk)
c3.metric("🎫 Open Tickets", total_tickets)
c4.metric("🟢 Healthy", healthy)

st.divider()
st.subheader("📊 Customer Insights")

left, right = st.columns(2)

risk_counts = df["Risk"].value_counts().reset_index()
risk_counts.columns = ["Risk", "Count"]

with left:
    st.write("### Customer Risk Distribution")
    pie = alt.Chart(risk_counts).mark_arc().encode(
        theta="Count",
        color="Risk",
        tooltip=["Risk", "Count"]
    )
    st.altair_chart(pie, use_container_width=True)

with right:
    st.write("### Open Tickets by Customer")
    bar = alt.Chart(df).mark_bar().encode(
        x="Customer",
        y="Open_Tickets",
        tooltip=["Customer", "Open_Tickets"]
    )
    st.altair_chart(bar, use_container_width=True)

st.divider()

st.subheader("🔍 Customer Search")

risk_filter = st.selectbox(
    "Filter by Risk",
    ["All"] + sorted(df["Risk"].unique().tolist())
)

filtered_df = df

if risk_filter != "All":
    filtered_df = df[df["Risk"] == risk_filter]

customer = st.selectbox(
    "Select Customer",
    filtered_df["Customer"]
)

row = filtered_df[filtered_df["Customer"] == customer].iloc[0]

c1,c2,c3=st.columns(3)
c1.metric("CRM Status", row["CRM_Status"])
c2.metric("Open Tickets", int(row["Open_Tickets"]))
c3.metric("Risk", row["Risk"])

if row["Risk"] == "High":
    st.error("🔴 High Risk Customer")

elif row["Risk"] == "Medium":
    st.warning("🟠 Needs Attention")

else:
    st.success("🟢 Healthy Customer")

st.subheader("Unified Customer View")
st.subheader("📋 Customer Profile")

col1, col2 = st.columns(2)

with col1:
    st.write("**Customer:**", row["Customer"])
    st.write("**Company:**", row["Company"])
    st.write("**Owner:**", row["Owner"])
    st.write("**CRM Status:**", row["CRM_Status"])

with col2:
    st.write("**Latest Issue:**", row["Latest_Issue"])
    st.write("**Last Email:**", row["Last_Email"])
    st.write("**Open Tickets:**", row["Open_Tickets"])
    st.write("**Next Best Action:**", row["Next Best Action"])

st.divider()

st.subheader("📈 Business Insights")

high_risk_count = len(df[df["Risk"] == "High"])
open_ticket_count = df["Open_Tickets"].sum()
top_issue = df["Latest_Issue"].value_counts().idxmax()

st.info(f"""
### Key Insights

• Total Customers: **{len(df)}**

• High Risk Customers: **{high_risk_count}**

• Total Open Tickets: **{open_ticket_count}**

• Most Common Issue: **{top_issue}**
""")

st.success("""
### Recommended Actions

✅ Prioritize high-risk customers.

✅ Resolve billing and support issues first.

✅ Schedule follow-up calls for customers with open tickets.

✅ Monitor customer health weekly.
""")
st.subheader("🤖 AI Customer Summary")

summary = f"""
Customer **{row['Customer']}** is currently **{row['CRM_Status']}**.

There are **{row['Open_Tickets']}** open support tickets.

The latest customer issue is **{row['Latest_Issue']}**.

The last recorded communication was:
**{row['Last_Email']}**

### Risk Level
{row['Risk']}

### Opportunity
Improve customer engagement by resolving current issues and maintaining proactive communication.

### Next Best Action
{row['Next Best Action']}
"""
st.markdown(summary)
st.divider()

st.download_button(
    label="📥 Download Customer Report",
    data=df.to_csv(index=False),
    file_name="customer360_report.csv",
    mime="text/csv"
)
