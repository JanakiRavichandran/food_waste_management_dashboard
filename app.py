import streamlit as st
import pandas as pd
import plotly.express as px
import altair as alt
from data import providers, receivers, food_listings, claims

# --- Page Config ---
st.set_page_config(page_title="Food Waste Management Dashboard", layout="wide")
st.title("🍲 Food Waste Management Dashboard")

# --- Sidebar: Universal Filters ---
st.sidebar.header("Filters")

all_cities = pd.concat([providers["City"], receivers["City"]]).unique()
selected_city = st.sidebar.multiselect("Select City", options=all_cities, default=all_cities)

provider_types = providers["Type"].unique()
selected_provider_type = st.sidebar.multiselect("Select Provider Type", options=provider_types, default=provider_types)

food_types = food_listings["Food_Type"].unique()
meal_types = food_listings["Meal_Type"].unique()
selected_food_type = st.sidebar.multiselect("Select Food Type", options=food_types, default=food_types)
selected_meal_type = st.sidebar.multiselect("Select Meal Type", options=meal_types, default=meal_types)

# --- Apply filters ---
filtered_providers = providers[(providers["City"].isin(selected_city)) & (providers["Type"].isin(selected_provider_type))]
filtered_receivers = receivers[(receivers["City"].isin(selected_city))]
filtered_food = food_listings[
    (food_listings["Location"].isin(selected_city)) &
    (food_listings["Provider_Type"].isin(selected_provider_type)) &
    (food_listings["Food_Type"].isin(selected_food_type)) &
    (food_listings["Meal_Type"].isin(selected_meal_type))
]

# --- Pre-merge claims for later use ---
merged_claims = pd.merge(claims, food_listings, on="Food_ID", how="left")
merged_claims = merged_claims[
    (merged_claims["Location"].isin(selected_city)) &
    (merged_claims["Provider_Type"].isin(selected_provider_type)) &
    (merged_claims["Food_Type"].isin(selected_food_type)) &
    (merged_claims["Meal_Type"].isin(selected_meal_type))
]

# --- KPI Cards ---
total_surplus = filtered_food['Quantity'].sum()
avg_claim_quantity = merged_claims['Quantity'].mean() if not merged_claims.empty else 0

kpi_col1, kpi_col2 = st.columns(2)
with kpi_col1:
    st.metric(label="🍽 Total Surplus Food Available", value=f"{total_surplus} units")
with kpi_col2:
    st.metric(label="📊 Average Claim Quantity per Receiver", value=f"{avg_claim_quantity:.2f} units")

# --- Columns for side-by-side charts ---
col1, col2 = st.columns(2)

# --- Chart 1: Active Providers & Receivers per City ---
with col1:
    prov_counts = filtered_providers.groupby("City")["Provider_ID"].nunique().reset_index()
    prov_counts.rename(columns={"Provider_ID": "Active_Providers"}, inplace=True)
    recv_counts = filtered_receivers.groupby("City")["Receiver_ID"].nunique().reset_index()
    recv_counts.rename(columns={"Receiver_ID": "Active_Receivers"}, inplace=True)
    chart1_df = pd.merge(prov_counts, recv_counts, on="City", how="outer").fillna(0)

    color_map = {"Active_Providers": "#1f77b4", "Active_Receivers": "#ff7f0e"}
    fig1 = px.bar(
        chart1_df,
        x="City",
        y=["Active_Providers", "Active_Receivers"],
        barmode="group",
        title="Active Providers & Receivers per City",
        color_discrete_map=color_map
    )
    fig1.update_layout(
        width=500, height=350,
        legend=dict(title="Legend", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig1, use_container_width=True)

# --- Chart 2: Top Provider Types by Quantity ---
with col2:
    provider_type_df = filtered_food.groupby("Provider_Type")["Quantity"].sum().reset_index()
    chart2 = alt.Chart(provider_type_df).mark_bar().encode(
        x='Quantity',
        y=alt.Y('Provider_Type', sort='-x'),
        color=alt.Color('Provider_Type', scale=alt.Scale(scheme='category10'), legend=alt.Legend(title="Provider Type", orient="top"))
    ).properties(
        title="Top Provider Types by Quantity",
        width=500,
        height=350
    )
    st.altair_chart(chart2, use_container_width=True)

# --- Side-by-side layout for Chart 3 and Chart 4 ---
col3, col4 = st.columns(2)

with col3:
    # Chart 3: Providers with Complete Contact
    filtered_providers['Complete_Contact'] = filtered_providers['Contact'].notnull() & (filtered_providers['Contact'] != "")
    contact_df = filtered_providers.groupby("City")['Complete_Contact'].agg(['sum','count']).reset_index()
    contact_df['Incomplete'] = contact_df['count'] - contact_df['sum']
    contact_df.rename(columns={'sum':'Complete'}, inplace=True)
    contact_melt = contact_df.melt(id_vars='City', value_vars=['Complete','Incomplete'], var_name='Contact_Status', value_name='Count')
    color_map3 = {"Complete":"#2ca02c","Incomplete":"#d62728"}
    fig3 = px.bar(contact_melt, x='City', y='Count', color='Contact_Status',
                  title='Percentage of Providers with Complete Contact per City',
                  color_discrete_map=color_map3, barmode='stack')
    fig3.update_layout(width=500, height=350,
                       legend=dict(title="Contact Status", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    # Chart 4: Top Receivers by Quantity Claimed
    top_receivers = merged_claims.groupby("Receiver_ID")["Quantity"].sum().reset_index()
    top_receivers = top_receivers.sort_values(by="Quantity", ascending=False).head(10)
    chart4 = alt.Chart(top_receivers).mark_bar().encode(
        x='Quantity',
        y=alt.Y('Receiver_ID', sort='-x', title='Receiver ID'),
        color=alt.Color('Receiver_ID', scale=alt.Scale(scheme='category10'),
                        legend=alt.Legend(title="Receiver", orient="top"))
    ).properties(title="Top Receivers by Quantity Claimed", width=500, height=350)
    st.altair_chart(chart4, use_container_width=True)



# --- Side-by-side layout for Chart 6 and Chart 7 ---
col5, col6 = st.columns(2)

with col5:
    # Chart 6: City with Highest Number of Active Food Listings
    city_listings = filtered_food.groupby("Location")["Food_ID"].count().reset_index()
    city_listings.rename(columns={"Food_ID": "Active_Listings"}, inplace=True)
    fig6 = px.bar(
        city_listings,
        x="Location",
        y="Active_Listings",
        title="Active Food Listings per City",
        color="Active_Listings",
        color_continuous_scale=px.colors.sequential.Viridis
    )
    fig6.update_layout(width=500, height=350, showlegend=False)
    st.plotly_chart(fig6, use_container_width=True)

with col6:
    # Chart 7: Food Type Distribution (Donut Chart)
    food_type_counts = filtered_food.groupby("Food_Type")["Food_ID"].count().reset_index()
    food_type_counts.rename(columns={"Food_ID": "Count"}, inplace=True)
    food_type_counts['Percentage'] = (food_type_counts['Count'] / food_type_counts['Count'].sum()) * 100
    fig7 = px.pie(
        food_type_counts,
        values='Count',
        names='Food_Type',
        hole=0.4,
        title="Food Listings Distribution by Type",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    st.plotly_chart(fig7, use_container_width=True)



# --- Side-by-side layout for Chart 9 and Chart 10 ---
col7, col8 = st.columns(2)

with col7:
    # Chart 9: Claims per Food Item & Claim-to-Availability Ratio
    claims_per_food = claims.groupby("Food_ID")["Claim_ID"].count().reset_index()
    food_quantity = food_listings[["Food_ID", "Quantity"]]
    merged_claims_ratio = pd.merge(claims_per_food, food_quantity, on="Food_ID", how="left")
    merged_claims_ratio["Claim_to_Availability_Ratio"] = merged_claims_ratio["Claim_ID"] / merged_claims_ratio["Quantity"]

    chart9 = alt.Chart(merged_claims_ratio).mark_bar().encode(
        x='Food_ID',
        y='Claim_ID',
        color=alt.Color('Claim_to_Availability_Ratio', scale=alt.Scale(scheme='blues'), legend=alt.Legend(title="Claim Ratio")),
        tooltip=['Food_ID', 'Claim_ID', 'Claim_to_Availability_Ratio']
    ).properties(
        title="Claims per Food Item & Claim-to-Availability Ratio",
        width=500,
        height=350
    )
    st.altair_chart(chart9, use_container_width=True)

with col8:
    # Chart 10: Providers with Highest % of Successful Claims
    successful_claims = claims[claims["Claim_Completion_Flag"] == 1]
    provider_success = pd.merge(successful_claims, food_listings, on="Food_ID", how="left")
    provider_total_claims = pd.merge(claims, food_listings, on="Food_ID", how="left")
    
    provider_success_rate = provider_success.groupby("Provider_ID")["Claim_ID"].count() / provider_total_claims.groupby("Provider_ID")["Claim_ID"].count()
    provider_success_rate = provider_success_rate.reset_index().fillna(0)
    provider_success_rate.columns = ["Provider_ID", "Success_Rate"]
    provider_success_rate = provider_success_rate.sort_values(by="Success_Rate", ascending=False).head(10)

    fig10 = px.bar(provider_success_rate, 
                   x="Success_Rate", 
                   y="Provider_ID", 
                   orientation="h",
                   title="Top Providers by Successful Claim %", 
                   color="Success_Rate", 
                   color_continuous_scale="Viridis")
    fig10.update_layout(width=500, height=350)
    st.plotly_chart(fig10, use_container_width=True)



# --- Side-by-side layout for Chart 11 and Chart 12 ---
col9, col10 = st.columns(2)

with col9:
    # Chart 11: Distribution of Claim Statuses
    claim_status_df = claims['Status'].value_counts().reset_index()
    claim_status_df.columns = ['Status', 'Count']
    fig11 = px.pie(claim_status_df, names='Status', values='Count', title='Distribution of Food Claim Statuses',
                   color_discrete_map={'Completed':'#2ca02c','Pending':'#ff7f0e','Canceled':'#d62728'})
    st.plotly_chart(fig11, use_container_width=True)

with col10:
    # Chart 12: Average Quantity of Food Claimed per Receiver
    merged_claims = pd.merge(claims, food_listings, on="Food_ID", how="left")
    avg_quantity_df = merged_claims.groupby("Receiver_ID")["Quantity"].mean().reset_index()
    chart12 = alt.Chart(avg_quantity_df).mark_boxplot().encode(
        x=alt.X('Quantity', title='Quantity Claimed'),
        y=alt.Y('Receiver_ID', title='Receiver ID'),
        color=alt.value("#1f77b4")
    ).properties(title='Average Quantity of Food Claimed per Receiver', width=500, height=350)
    st.altair_chart(chart12, use_container_width=True)



# --- Side-by-side layout for Chart 13 and Chart 14 ---
col11, col12 = st.columns(2)


# --- Chart 13: Meal Type with Largest Share of Total Claims ---
with col11:
    merged_claims = pd.merge(claims, food_listings, on="Food_ID", how="left")
    merged_claims = merged_claims[
        (merged_claims["Location"].isin(selected_city)) &
        (merged_claims["Provider_Type"].isin(selected_provider_type)) &
        (merged_claims["Food_Type"].isin(selected_food_type)) &
        (merged_claims["Meal_Type"].isin(selected_meal_type))
    ]
    meal_claims = merged_claims.groupby("Meal_Type")["Quantity"].sum().reset_index()
    fig13 = px.bar(meal_claims, x="Meal_Type", y="Quantity",
                   title="Meal Type with Largest Share of Total Claims",
                   color="Meal_Type",
                   color_discrete_sequence=px.colors.qualitative.Pastel)
    fig13.update_layout(width=500, height=350, xaxis_title="Meal Type", yaxis_title="Quantity")
    st.plotly_chart(fig13, use_container_width=True)

# --- Chart 14: Total Quantity Donated by Each Provider Across Cities ---
with col12:
    provider_city_df = food_listings.groupby(["Location", "Provider_ID"])["Quantity"].sum().reset_index()
    fig14 = px.bar(provider_city_df, x="Provider_ID", y="Quantity", color="Location",
                   title="Total Quantity Donated by Provider Across Cities",
                   barmode="stack",
                   color_discrete_sequence=px.colors.qualitative.Set3)
    fig14.update_layout(width=500, height=350, xaxis_title="Provider ID", yaxis_title="Quantity")
    st.plotly_chart(fig14, use_container_width=True)



# --- Chart 15: Total Food Quantity by City (Full Width) ---
st.subheader("Total Food Quantity by City")

# Aggregate total quantity per city
city_quantity = filtered_food.groupby("Location")["Quantity"].sum().reset_index()
city_quantity = city_quantity.sort_values(by="Quantity", ascending=False)

# Plotly Line Chart
fig15 = px.line(
    city_quantity,
    x="Location",
    y="Quantity",
    markers=True,
    title="Total Food Quantity by City",
    labels={"Location": "City", "Quantity": "Total Quantity"}
)

# Layout adjustments
fig15.update_layout(
    width=1100,  # full width
    height=400,
    xaxis_title="City",
    yaxis_title="Total Quantity",
    showlegend=False
)

st.plotly_chart(fig15, use_container_width=True)



# --- Chart 16: Food Type Demand vs Availability ---
st.subheader("📊 Food Type Demand vs Availability")

# Total quantity listed per food type
food_availability = filtered_food.groupby("Food_Type")["Quantity"].sum().reset_index()
food_availability.rename(columns={"Quantity":"Available_Quantity"}, inplace=True)

# Total quantity claimed per food type
merged_claims = pd.merge(claims, food_listings, on="Food_ID", how="left")
merged_claims = merged_claims[
    (merged_claims["Location"].isin(selected_city)) &
    (merged_claims["Provider_Type"].isin(selected_provider_type)) &
    (merged_claims["Food_Type"].isin(selected_food_type)) &
    (merged_claims["Meal_Type"].isin(selected_meal_type))
]

food_claims = merged_claims.groupby("Food_Type")["Quantity"].sum().reset_index()
food_claims.rename(columns={"Quantity":"Claimed_Quantity"}, inplace=True)

# Merge availability and claims
food_demand_df = pd.merge(food_availability, food_claims, on="Food_Type", how="left").fillna(0)

# Plot grouped bar chart
fig16 = px.bar(
    food_demand_df,
    x="Food_Type",
    y=["Available_Quantity", "Claimed_Quantity"],
    barmode="group",
    title="Food Type: Available vs Claimed",
    color_discrete_map={"Available_Quantity":"#1f77b4","Claimed_Quantity":"#ff7f0e"}
)
fig16.update_layout(
    width=900, height=400,
    legend=dict(title="Legend", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

st.plotly_chart(fig16, use_container_width=True)


