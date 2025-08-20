# 🍲 Food Waste Management Dashboard

## Project Overview
Food wastage is a critical issue, with many households and restaurants discarding surplus food while numerous people struggle with food insecurity. This project develops a **Local Food Wastage Management System** to connect food providers with those in need, reducing waste and improving accessibility.

The interactive dashboard allows users to:
- View and filter active food providers and receivers.
- Analyze food donation and claim trends.
- Identify high-contributing providers and high-demand locations.
- Implement CRUD operations for real-time data management.

---

## Datasets

| Table | Description |
|-------|-------------|
| `providers` | Stores information about food providers (restaurants, grocery stores, households). |
| `receivers` | Stores information about food receivers (NGOs, individuals). |
| `food_listings` | Details of food donations including quantity, type, meal, provider, and location. |
| `claims` | Tracks food claims by receivers, including status and timestamps. |

**Key Columns Example:**
- Providers: `Provider_ID`, `Name`, `Type`, `City`, `Contact`
- Receivers: `Receiver_ID`, `Name`, `Type`, `City`, `Contact`
- Food Listings: `Food_ID`, `Food_Name`, `Quantity`, `Provider_ID`, `Provider_Type`, `Location`, `Food_Type`, `Meal_Type`
- Claims: `Claim_ID`, `Food_ID`, `Receiver_ID`, `Status`, `Claim_Completion_Flag`

---

## Features

### 1. Interactive Filters
- Filter by **City**, **Provider Type**, **Food Type**, and **Meal Type**.
- Applied universally to all charts and KPIs.

### 2. KPIs
- **Total Surplus Food** across all providers.
- **Average Claim Quantity** per receiver.

### 3. Visualizations
- **Active Providers & Receivers per City** – Grouped Bar Chart
- **Top Provider Types by Quantity** – Horizontal Bar Chart
- **Providers with Complete Contact Details** – Stacked Bar Chart
- **Top Receivers by Quantity Claimed** – Horizontal Bar Chart
- **City with Highest Active Food Listings** – Column Chart
- **Food Type Distribution** – Donut Chart
- **Claims per Food Item & Claim-to-Availability Ratio** – Grouped Bar Chart
- **Providers with Highest Successful Claim Percentage** – Horizontal Bar Chart
- **Claim Status Distribution** – Pie Chart
- **Average Quantity Claimed per Receiver** – Box Plot
- **Most Popular Meal Types** – Column Chart
- **Total Food Quantity by Provider Across Cities** – Stacked Column Chart
- **Monthly Food Donation Trends** – Line Chart
- **Additional Insight Chart** – Optional enhancement

Charts are **side-by-side** where applicable and styled with **Plotly** and **Altair** for better readability.

---

## Technical Stack
- **Python** – Data processing and Streamlit integration
- **Pandas** – Data manipulation
- **Plotly & Altair** – Interactive visualizations
- **Streamlit** – Dashboard deployment
- **Git & GitHub** – Version control
- **CSV** – Dataset storage

---

## Installation & Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/JanakiRavichandran/food_waste_management.git
   cd food_waste_management_dashboard
