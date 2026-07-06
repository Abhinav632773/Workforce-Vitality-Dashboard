import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIG ---
st.set_page_config(page_title="HR Diagnostics Dashboard", page_icon="📊", layout="wide")

# --- LOAD AND PREPROCESS DATA ---
@st.cache_data
def load_data():
    df = pd.read_csv("Palo Alto Networks.csv")
    
    # Step 1: Normalization
    sat_cols = ['EnvironmentSatisfaction', 'JobInvolvement', 'JobSatisfaction', 'RelationshipSatisfaction', 'WorkLifeBalance']
    for col in sat_cols:
        df[col + '_Norm'] = (df[col] - 1) / 3.0  # Min-Max scaling for 1-4 scale
        
    # Step 2: Engagement Index
    core_sat_cols = ['JobInvolvement_Norm', 'JobSatisfaction_Norm', 'EnvironmentSatisfaction_Norm', 'RelationshipSatisfaction_Norm']
    df['Engagement_Index'] = df[core_sat_cols].mean(axis=1)
    
    # Step 3: Burnout Risk
    def get_burnout_risk(row):
        if row['OverTime'] == 'Yes' and row['WorkLifeBalance'] <= 2:
            return 'High'
        elif row['OverTime'] == 'Yes' or row['WorkLifeBalance'] <= 2:
            return 'Medium'
        return 'Low'
    
    df['Burnout_Risk'] = df.apply(get_burnout_risk, axis=1)
    
    # Step 4: Satisfaction Stability Score
    # Inverse of standard deviation of the 4 core metrics. Max std for 0-1 scale is 0.5.
    df['Satisfaction_Stability'] = 1.0 - (df[core_sat_cols].std(axis=1).fillna(0) / 0.5)
    df['Satisfaction_Stability'] = df['Satisfaction_Stability'].clip(lower=0, upper=1)
    
    # Step 5: Workload Stress Indicator
    travel_map = {'Non-Travel': 0.0, 'Travel_Rarely': 0.5, 'Travel_Frequently': 1.0}
    df['Travel_Score'] = df['BusinessTravel'].map(travel_map)
    df['OverTime_Score'] = (df['OverTime'] == 'Yes').astype(float)
    dist_min, dist_max = df['DistanceFromHome'].min(), df['DistanceFromHome'].max()
    if dist_max > dist_min:
        df['Commute_Score'] = (df['DistanceFromHome'] - dist_min) / (dist_max - dist_min)
    else:
        df['Commute_Score'] = 0.0
        
    df['Workload_Stress'] = (df['Travel_Score'] + df['OverTime_Score'] + df['Commute_Score']) / 3.0
    
    # KPIs Labels
    df['Attrition_Label'] = df['Attrition'].map({1: 'Yes', 0: 'No'})
    
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}. Please ensure 'Palo Alto Networks.csv' is in the same directory.")
    st.stop()

# --- SIDEBAR CONTROLS ---
st.sidebar.title("Diagnostic Filters")

selected_dept = st.sidebar.multiselect("Department", options=df['Department'].unique(), default=df['Department'].unique())
selected_role = st.sidebar.multiselect("Job Role", options=df['JobRole'].unique(), default=df['JobRole'].unique())
overtime_toggle = st.sidebar.radio("OverTime Status", options=['All', 'Yes', 'No'])

# Move slider below radio buttons but without default values overriding things
engagement_threshold = st.sidebar.slider("Engagement Threshold (Alerts)", 0.0, 1.0, 0.4)
tenure_range = st.sidebar.slider("Years At Company", int(df['YearsAtCompany'].min()), int(df['YearsAtCompany'].max()), (int(df['YearsAtCompany'].min()), int(df['YearsAtCompany'].max())))

# --- FILTER DATA ---
filtered_df = df[df['Department'].isin(selected_dept) & df['JobRole'].isin(selected_role)]
if overtime_toggle != 'All':
    filtered_df = filtered_df[filtered_df['OverTime'] == overtime_toggle]
filtered_df = filtered_df[(filtered_df['YearsAtCompany'] >= tenure_range[0]) & (filtered_df['YearsAtCompany'] <= tenure_range[1])]

# --- MAIN DASHBOARD ---
st.title("Employee Engagement, Satisfaction, & Burnout Diagnostics")
st.markdown("Proactive Early-Warning System for HR Interventions")

# --- TOP KPIs ---
st.markdown("### Organizational Health KPIs")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Avg Engagement Index", f"{filtered_df['Engagement_Index'].mean():.2f}")
col2.metric("Satisfaction Stability", f"{filtered_df['Satisfaction_Stability'].mean():.2f}")
col3.metric("Workload Stress (0-1)", f"{filtered_df['Workload_Stress'].mean():.2f}")
col4.metric("Avg Work-Life Balance (1-4)", f"{filtered_df['WorkLifeBalance'].mean():.2f}")
col5.metric("High Burnout Risk %", f"{(filtered_df['Burnout_Risk'] == 'High').mean():.1%}")

st.divider()

# --- ROW 1: Engagement Health Overview ---
st.subheader("Engagement Health Overview")
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    fig_eng_hist = px.histogram(filtered_df, x="Engagement_Index", nbins=20, color="Attrition_Label",
                           title="Distribution of Engagement Scores",
                           color_discrete_map={'Yes': 'red', 'No': 'blue'},
                           opacity=0.7)
    fig_eng_hist.add_vline(x=engagement_threshold, line_dash="dash", line_color="orange", annotation_text="Alert Threshold")
    st.plotly_chart(fig_eng_hist, use_container_width=True)

with row1_col2:
    # Radar chart for satisfaction dimensions
    sat_cols = ['EnvironmentSatisfaction', 'JobInvolvement', 'JobSatisfaction', 'RelationshipSatisfaction']
    sat_means = filtered_df.groupby('Attrition_Label')[sat_cols].mean().reset_index()
    if not sat_means.empty:
        sat_melt = sat_means.melt(id_vars='Attrition_Label', value_vars=sat_cols, var_name='Metric', value_name='Average Score')
        fig_radar = px.line_polar(sat_melt, r='Average Score', theta='Metric', color='Attrition_Label', line_close=True,
                                title="Satisfaction Dimensions Breakdown",
                                color_discrete_map={'Yes': 'red', 'No': 'blue'})
        fig_radar.update_layout(polar=dict(radialaxis=dict(range=[1, 4])))
        st.plotly_chart(fig_radar, use_container_width=True)
    else:
        st.info("No data available for radar chart.")

st.divider()

# --- ROW 2: Burnout Risk Dashboard ---
st.subheader("Burnout Risk Dashboard")
row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    risk_counts = filtered_df['Burnout_Risk'].value_counts().reset_index()
    risk_counts.columns = ['Risk Level', 'Count']
    fig_burn = px.pie(risk_counts, names='Risk Level', values='Count', hole=0.4,
                      title="Workforce Burnout Risk Breakdown",
                      color='Risk Level', color_discrete_map={'High': '#ef4444', 'Medium': '#f59e0b', 'Low': '#10b981'})
    st.plotly_chart(fig_burn, use_container_width=True)

with row2_col2:
    # Stacked bar chart for Overtime vs WLB
    wlb_ot = filtered_df.groupby(['WorkLifeBalance', 'OverTime']).size().reset_index(name='Count')
    fig_burn_imbalance = px.bar(wlb_ot, x='WorkLifeBalance', y='Count', color='OverTime', barmode='stack',
                                title="Overtime vs Work-Life Imbalance",
                                color_discrete_map={'Yes': '#ef4444', 'No': '#3b82f6'})
    fig_burn_imbalance.update_layout(xaxis_title="Work-Life Balance Score (1 = Bad, 4 = Good)")
    st.plotly_chart(fig_burn_imbalance, use_container_width=True)


st.divider()

# --- ROW 3: Role & Career Stage Analysis ---
st.subheader("Role & Career Stage Analysis")
row3_col1, row3_col2 = st.columns(2)

with row3_col1:
    # Heatmap of Engagement by Job Role and Level
    role_level_eng = filtered_df.groupby(['JobRole', 'JobLevel'])['Engagement_Index'].mean().reset_index()
    fig_role = px.density_heatmap(role_level_eng, x="JobRole", y="JobLevel", z="Engagement_Index",
                                  title="Engagement by Job Role and Level",
                                  color_continuous_scale="RdYlGn", histfunc="avg")
    fig_role.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_role, use_container_width=True)

with row3_col2:
    tenure_eng = filtered_df.groupby('YearsInCurrentRole')['Engagement_Index'].mean().reset_index()
    fig_tenure = px.line(tenure_eng, x="YearsInCurrentRole", y="Engagement_Index", markers=True,
                         title="Engagement Trends vs. Years in Current Role")
    fig_tenure.add_hrect(y0=0, y1=engagement_threshold, line_width=0, fillcolor="red", opacity=0.1, annotation_text="Danger Zone")
    st.plotly_chart(fig_tenure, use_container_width=True)

st.divider()

# --- ROW 4: Manager Action Panel ---
st.subheader("Manager Action Panel")
st.markdown("Employees flagged for potential early intervention based on low engagement or high burnout risk.")

alert_df = filtered_df[(filtered_df['Engagement_Index'] < engagement_threshold) | (filtered_df['Burnout_Risk'] == 'High')]
if not alert_df.empty:
    st.dataframe(alert_df[['Department', 'JobRole', 'JobLevel', 'OverTime', 'WorkLifeBalance', 'Workload_Stress', 'Satisfaction_Stability', 'Engagement_Index', 'Burnout_Risk']].sort_values('Engagement_Index'),
                 use_container_width=True)
else:
    st.success("No employees currently flag the intervention criteria within the selected filters.")
