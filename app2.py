import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="ETL Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- TITLE ---------------- #

st.title("📊 ETL Data Processing Dashboard")
st.markdown("Interactive dashboard for university dataset analysis")

# ---------------- DATABASE CONNECTION ---------------- #

engine = create_engine('sqlite:///university_data.db')

# ---------------- LOAD DATA ---------------- #

try:
    df = pd.read_sql("SELECT * FROM california_universities", engine)

    # ---------------- SIDEBAR ---------------- #

    st.sidebar.header("Dashboard Filters")

    search_university = st.sidebar.text_input("Search University")

    # Filter dataframe
    filtered_df = df.copy()

    if search_university:
        filtered_df = filtered_df[
            filtered_df['name'].str.contains(search_university, case=False)
        ]

    # ---------------- METRICS ---------------- #

    st.subheader("📌 Key Metrics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Universities", len(filtered_df))

    with col2:
        st.metric("Total Domains", filtered_df['domains'].nunique())

    with col3:
        st.metric("Country", filtered_df['country'].iloc[0])

    # ---------------- DATA TABLE ---------------- #

    st.subheader("📋 University Dataset")

    st.dataframe(filtered_df, use_container_width=True)

    # ---------------- BAR CHART ---------------- #

    st.subheader("📈 University Domain Distribution")

    domain_count = filtered_df['domains'].value_counts().head(10)

    fig_bar = px.bar(
        x=domain_count.index,
        y=domain_count.values,
        labels={'x': 'Domain', 'y': 'Count'},
        title="Top University Domains"
    )

    st.plotly_chart(fig_bar, use_container_width=True)

    # ---------------- PIE CHART ---------------- #

    st.subheader("🥧 Country Distribution")

    country_count = filtered_df['country'].value_counts()

    fig_pie = px.pie(
        values=country_count.values,
        names=country_count.index,
        title="University Country Distribution"
    )

    st.plotly_chart(fig_pie, use_container_width=True)

    # ---------------- SEARCH RESULTS ---------------- #

    st.subheader("🔍 Search Results")

    if search_university:
        st.success(f"Showing results for: {search_university}")
        st.dataframe(filtered_df)

    # ---------------- DOWNLOAD CSV ---------------- #

    st.subheader("⬇️ Download Processed Dataset")

    csv = filtered_df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="Download CSV",
        data=csv,
        file_name='processed_university_data.csv',
        mime='text/csv'
    )

except Exception as e:
    st.error(f"Error loading dashboard: {e}")