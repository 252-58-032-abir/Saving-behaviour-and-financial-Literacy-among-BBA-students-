import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Saving Behaviour Dashboard",
    page_icon="💰",
    layout="wide"
)

# Title and Description
st.title("💰 Saving Behaviour & Spending Dashboard")
st.markdown("An interactive visualizer for the saving and spending dataset.")

# Load Data
@st.cache_data
def load_data():
    # Attempt to load local cleaned file; fallback to a dummy/raw structure if not found
    try:
        df = pd.read_csv("cleaned_survey.csv")
    except FileNotFoundError:
        try:
            df = pd.read_csv("/content/drive/MyDrive/saving behaviour/cleaned_survey.csv")
        except FileNotFoundError:
            st.error("Cleaned CSV file not found. Please upload 'cleaned_survey.csv' to the same directory.")
            return pd.DataFrame()
    return df

df = load_data()

if not df.empty:
    # --- SIDEBAR FILTERS ---
    st.sidebar.header("Global Filters")
    
    location_filter = st.sidebar.multiselect(
        "Select Location:",
        options=df["location"].unique(),
        default=df["location"].unique()
    )
    
    income_filter = st.sidebar.multiselect(
        "Select Monthly Income Range:",
        options=df["monthly_income_range"].dropna().unique(),
        default=df["monthly_income_range"].dropna().unique()
    )
    
    # Apply Filters
    filtered_df = df[
        (df["location"].isin(location_filter)) &
        (df["monthly_income_range"].isin(income_filter))
    ]
    
    # --- KPI METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Respondents", f"{len(filtered_df):,}")
    with col2:
        total_paid = filtered_df["total_amount_paid"].sum()
        st.metric("Total Spending", f"₦{total_paid:,.2f}")
    with col3:
        total_saved = filtered_df["amount_saved"].sum()
        st.metric("Total Saved", f"₦{total_saved:,.2f}")
    with col4:
        avg_rate = filtered_df["savings_rate"].mean()
        st.metric("Avg Savings Rate", f"{avg_rate:.2f}%")
        
    st.markdown("--- ")
    
    # --- TABS ---
    tab1, tab2, tab3 = st.tabs(["📊 Demographics & Saving Behaviour", "💸 Spending Patterns", "🔍 Raw Data"])
    
    with tab1:
        st.subheader("Demographics Overview")
        col_left, col_right = st.columns(2)
        
        with col_left:
            fig_behav = px.histogram(
                filtered_df, 
                x="saving_behaviour", 
                color="saving_behaviour",
                title="Distribution of Saving Behaviour"
            )
            st.plotly_chart(fig_behav, use_container_width=True)
            
        with col_right:
            fig_income = px.histogram(
                filtered_df, 
                x="monthly_income_range", 
                color="saving_behaviour",
                barmode="group",
                title="Saving Behaviour by Income"
            )
            st.plotly_chart(fig_income, use_container_width=True)
            
    with tab2:
        st.subheader("Spending & Saving Relationships")
        
        fig_scatter = px.scatter(
            filtered_df, 
            x="total_amount_paid", 
            y="amount_saved", 
            color="saving_behaviour",
            hover_data=["occupation", "age_bracket"],
            opacity=0.7, 
            title="Amount Paid vs Amount Saved"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        col_sp1, col_sp2 = st.columns(2)
        with col_sp1:
            top_prod = filtered_df["product_description"].value_counts().reset_index()
            top_prod.columns = ["product_description", "count"]
            fig_prod = px.bar(
                top_prod,
                x="count",
                y="product_description",
                orientation="h",
                title="Top Spending Products"
            ).update_yaxes(autorange="reversed")
            st.plotly_chart(fig_prod, use_container_width=True)
            
        with col_sp2:
            fig_trans = px.box(
                filtered_df,
                x="transaction_type",
                y="total_amount_paid",
                color="transaction_type",
                title="Spending Distribution by Transaction Type"
            )
            st.plotly_chart(fig_trans, use_container_width=True)
            
    with tab3:
        st.subheader("Dataset Preview")
        st.dataframe(filtered_df)
