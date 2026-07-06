# HR Diagnostics Dashboard

This repository contains the HR Diagnostics Dashboard, a Streamlit application designed to provide a proactive early-warning system for employee engagement, satisfaction, and burnout risk. The dashboard helps HR teams and managers identify at-risk employees and intervene before attrition occurs.

## Stage-Wise Feature Extraction & Analysis

The data pipeline processes raw HR data into actionable metrics through a multi-stage approach. Here is a breakdown of how the features are extracted and analyzed:

### Stage 1: Data Normalization
**Objective:** Standardize subjective satisfaction scores to ensure fair, cross-departmental comparability.
**Extracted Features:**
- `EnvironmentSatisfaction_Norm`
- `JobInvolvement_Norm`
- `JobSatisfaction_Norm`
- `RelationshipSatisfaction_Norm`
- `WorkLifeBalance_Norm`
**Methodology:** The raw scores (which are on a 1-4 scale) are Min-Max scaled using the formula `(Score - 1) / 3.0` to convert them into a normalized 0.0 to 1.0 scale.

### Stage 2: Engagement Index Construction
**Objective:** Create a holistic health indicator for the workforce.
**Extracted Feature:** `Engagement_Index`
**Methodology:** We mathematically combine the normalized scores of `JobInvolvement`, `JobSatisfaction`, `EnvironmentSatisfaction`, and `RelationshipSatisfaction` by calculating their mean. This yields a single comprehensive Engagement Score ranging from 0 to 1, serving as the primary baseline for employee health.

### Stage 3: Burnout Risk Flagging
**Objective:** Identify employees facing high burnout risk.
**Extracted Feature:** `Burnout_Risk`
**Methodology:** We evaluate burnout risk based on chronic workload and self-reported work-life balance:
- **High Risk:** Employees with chronic overtime (`OverTime == 'Yes'`) AND poor work-life balance (`WorkLifeBalance <= 2`).
- **Medium Risk:** Employees with either chronic overtime OR poor work-life balance.
- **Low Risk:** Employees with no overtime and a healthy work-life balance (> 2).

### Stage 4: Satisfaction Stability Score
**Objective:** Measure the consistency of an employee's satisfaction across multiple dimensions (job, environment, relationship).
**Extracted Feature:** `Satisfaction_Stability`
**Methodology:** We calculate the standard deviation across the 4 core satisfaction metrics. A lower variance indicates higher consistency. We invert and normalize this to create a Stability Score from 0 to 1, where 1 indicates perfect consistency.

### Stage 5: Workload Stress Indicator
**Objective:** Quantify external compounding stressors beyond just standard hours.
**Extracted Feature:** `Workload_Stress`
**Methodology:** We compute an index from 0 to 1 based on three primary factors: 
- `OverTime` (0 for No, 1 for Yes)
- `BusinessTravel` (0 for None, 0.5 for Rarely, 1 for Frequently)
- `DistanceFromHome` (Normalized commute distance)

### Stage 6: KPI & Dashboarding Labels
**Objective:** Prepare readable labels and key performance indicators (KPIs) for the interactive dashboard.
**Extracted Feature:** `Attrition_Label`
**Methodology:** The binary `Attrition` metric (1/0) is mapped to readable 'Yes'/'No' labels for visualization.

---

## Dashboard Analysis & Modules

The application visualizes these extracted features across several interactive modules:

### 1. Organizational Health KPIs
Provides a high-level summary of the workforce, including the Average Engagement Index, Satisfaction Stability, Workload Stress Indicator, Average Work-Life Balance, and High Burnout Risk %.

### 2. Engagement Health Overview
Contains a distribution histogram of `Engagement_Index` against `Attrition` and a **Radar Chart** plotting the breakdown of individual satisfaction metrics.
**Analysis:** The histogram shows how attrition correlates with engagement, while the radar chart allows us to diagnose specifically which dimension of satisfaction (e.g., Environment vs Job) is suffering most for those who leave.

### 3. Burnout Risk Dashboard
A pie chart breaking down the workforce by `Burnout_Risk` levels, alongside a **Stacked Bar Chart** showing `OverTime` volume against `WorkLifeBalance`.
**Analysis:** This highlights the segments of the workforce facing work-life imbalance and overtime stressors. The stacked bar visualization explicitly proves how chronic overtime degrades self-reported work-life balance.

### 4. Role & Career Stage Analysis
A **Heatmap** visualizing the engagement spread across `JobRole` and `JobLevel`, along with a trendline of engagement against `YearsInCurrentRole`.
**Analysis:** A critical danger zone often emerges when employees remain in the same role without progression (career-stage stagnation). HR can use the heatmap to pinpoint exactly which hierarchical levels within specific job families are at the highest risk.

### 5. Manager Action Panel
A targeted table of employees flagged for early intervention.
**Analysis:** This panel dynamically filters for employees whose `Engagement_Index` falls below the alert threshold OR who are flagged as High `Burnout_Risk`. Managers can use this targeted list to initiate "stay interviews" and targeted workload balancing for priority interventions.

## How to Run the Application

To run the Streamlit dashboard locally, ensure you have the required dependencies installed and execute the following command:

```bash
streamlit run app.py
```
