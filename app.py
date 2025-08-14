import streamlit as st
import numpy as np 
import pandas as pd
import plotly.express as px


# Page config
st.set_page_config(layout="wide", page_title="Israeli-Palestinian Conflict Dashboard")
st.title("🇵🇸🇮🇱 Conflict Fatalities Dashboard (2000-2023)")

# Load data
@st.cache_data
def load_data():
    return pd.read_csv("data.csv")

df = load_data()

# Convert date columns
df['date_of_death'] = pd.to_datetime(df['date_of_death'])
df['year'] = df['date_of_death'].dt.year

# Sidebar filters
st.sidebar.header("🔍 Filters")
selected_years = st.sidebar.slider("Select Year Range", 
                                   int(df['year'].min()), 
                                   int(df['year'].max()), 
                                   (int(df['year'].min()), int(df['year'].max())))

regions = st.sidebar.multiselect("Select Regions", 
                                df['event_location_region'].unique(),
                                default=df['event_location_region'].unique())

citizenships = st.sidebar.multiselect("Select Citizenship", 
                                     df['citizenship'].unique(),
                                     default=df['citizenship'].unique())

# Filter data
filtered_df = df[
    (df['year'] >= selected_years[0]) & 
    (df['year'] <= selected_years[1]) &
    (df['event_location_region'].isin(regions)) &
    (df['citizenship'].isin(citizenships))
]

# Key metrics
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Fatalities", f"{len(filtered_df):,}")
with col2:
    st.metric("Palestinian Deaths", f"{len(filtered_df[filtered_df['citizenship']=='Palestinian']):,}")
with col3:
    st.metric("Israeli Deaths", f"{len(filtered_df[filtered_df['citizenship']=='Israeli']):,}")
with col4:
    minors = filtered_df[filtered_df['age'] < 18]
    st.metric("Minors Killed", f"{len(minors):,}")

# Main charts
col1, col2 = st.columns(2)

with col1:
    # Fatalities over time
    yearly = filtered_df.groupby('year').size().reset_index(name='count')
    fig = px.line(yearly, x='year', y='count', 
                  title='Annual Fatalities Trend',
                  markers=True)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    # Citizenship distribution
    cit_counts = filtered_df['citizenship'].value_counts()
    fig = px.pie(values=cit_counts.values, 
                 names=cit_counts.index,
                 title='Deaths by Citizenship')
    st.plotly_chart(fig, use_container_width=True)

# Regional breakdown
col3, col4 = st.columns(2)

with col3:
    # Top locations
    top_locs = filtered_df['event_location'].value_counts().head(10)
    fig = px.bar(x=top_locs.values, y=top_locs.index, 
                 orientation='h',
                 title='Top 10 Incident Locations',
                 labels={'x': 'Deaths', 'y': 'Location'})
    st.plotly_chart(fig, use_container_width=True)

with col4:
    # Age distribution
    fig = px.histogram(filtered_df, x='age', nbins=30,
                       title='Age Distribution of Fatalities',
                       labels={'age': 'Age (years)'})
    st.plotly_chart(fig, use_container_width=True)

# Cause of death breakdown
st.subheader("⚔️ Primary Causes of Death")
cause_counts = filtered_df['type_of_injury'].value_counts().head(5)
fig = px.treemap(
    names=cause_counts.index,
    parents=[""] * len(cause_counts),
    values=cause_counts.values,
    title="Top 5 Causes of Death"
)
st.plotly_chart(fig, use_container_width=True)

# Detailed data table
st.subheader("📋 Detailed Records")
st.dataframe(
    filtered_df[['name', 'date_of_death', 'age', 'citizenship', 
                 'event_location', 'type_of_injury', 'killed_by']].head(100),
    use_container_width=True
)

# Download button
csv = filtered_df.to_csv(index=False)
st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name=f"conflict_fatalities_{selected_years[0]}_{selected_years[1]}.csv",
    mime="text/csv"
)