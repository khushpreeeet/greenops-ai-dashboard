# recommend.py

import pandas as pd
import streamlit as st
import random


# =====================================================
# CONFIG
# =====================================================

HIGH_CARBON_REGIONS = [
    "us-east-1",
    "ap-south-1",
    "eastus",
    "centralindia"
]

AI_MESSAGES = {
    "rightsizing": [
        "Rightsize underutilized workloads to reduce waste.",
        "Consolidate low-utilization VMs for better efficiency.",
        "Reduce oversized instances to improve sustainability."
    ],

    "idle": [
        "Idle resources detected. Schedule automatic shutdowns.",
        "Enable off-hours shutdown policies.",
        "Consider server hibernation during inactive periods."
    ],

    "storage": [
        "Move cold data to cheaper archival storage.",
        "Enable lifecycle policies to reduce storage footprint.",
        "Archive infrequently accessed data."
    ],

    "region": [
        "Consider migrating workloads to greener cloud regions.",
        "Carbon intensity is high in this region.",
        "A greener region may reduce emissions significantly."
    ],

    "ec2": [
        "EC2 instances appear oversized.",
        "Review EC2 sizing and utilization patterns.",
        "Downsize EC2 resources where possible."
    ],

    "s3": [
        "Enable S3 lifecycle management.",
        "Transition data into Glacier storage tiers.",
        "Review storage retention policies."
    ]
}


# =====================================================
# HELPERS
# =====================================================

def calculate_priority(cpu, co2e):

    if co2e > 100:
        return "Critical"

    if cpu < 10:
        return "High"

    if cpu < 30:
        return "Medium"

    return "Low"


def calculate_green_score_gain(cost_saving, carbon_saving):

    gain = (
        (carbon_saving * 0.1) +
        (cost_saving * 0.05)
    )

    return round(gain, 1)


# =====================================================
# RECOMMENDATION ENGINE
# =====================================================

def generate_recommendations(df):

    recommendations = []

    for _, row in df.iterrows():

        project = row.get("project", "Unknown")

        cost = float(row.get("cost", 0))
        co2e = float(row.get("co2e", 0))
        cpu = float(row.get("cpu_utilization", 0))
        storage = float(row.get("storage_gb", 0))
        vm_count = float(row.get("vm_count", 0))

        service = str(row.get("service", "")).upper()
        region = str(row.get("region", "")).lower()

        # =================================================
        # RULE 1: UNDERUTILIZED VM
        # =================================================

        if cpu < 20 and vm_count > 2:

            cost_saving = round(cost * 0.25, 2)
            carbon_saving = round(co2e * 0.20, 2)

            recommendations.append({
                "project": project,
                "priority": calculate_priority(cpu, co2e),
                "recommendation":
                    random.choice(AI_MESSAGES["rightsizing"]),
                "estimated_cost_saving": cost_saving,
                "estimated_co2_reduction": carbon_saving,
                "green_score_gain":
                    calculate_green_score_gain(
                        cost_saving,
                        carbon_saving
                    )
            })

        # =================================================
        # RULE 2: IDLE RESOURCE
        # =================================================

        if cpu < 10:

            cost_saving = round(cost * 0.40, 2)
            carbon_saving = round(co2e * 0.35, 2)

            recommendations.append({
                "project": project,
                "priority": "High",
                "recommendation":
                    random.choice(AI_MESSAGES["idle"]),
                "estimated_cost_saving": cost_saving,
                "estimated_co2_reduction": carbon_saving,
                "green_score_gain":
                    calculate_green_score_gain(
                        cost_saving,
                        carbon_saving
                    )
            })

        # =================================================
        # RULE 3: STORAGE WASTE
        # =================================================

        if storage > 1000:

            cost_saving = round(cost * 0.15, 2)
            carbon_saving = round(co2e * 0.10, 2)

            recommendations.append({
                "project": project,
                "priority": "Medium",
                "recommendation":
                    random.choice(AI_MESSAGES["storage"]),
                "estimated_cost_saving": cost_saving,
                "estimated_co2_reduction": carbon_saving,
                "green_score_gain":
                    calculate_green_score_gain(
                        cost_saving,
                        carbon_saving
                    )
            })

        # =================================================
        # RULE 4: REGION OPTIMIZATION
        # =================================================

        if region in HIGH_CARBON_REGIONS:

            carbon_saving = round(co2e * 0.30, 2)

            recommendations.append({
                "project": project,
                "priority": "Medium",
                "recommendation":
                    random.choice(AI_MESSAGES["region"]),
                "estimated_cost_saving": 0,
                "estimated_co2_reduction": carbon_saving,
                "green_score_gain":
                    calculate_green_score_gain(
                        0,
                        carbon_saving
                    )
            })

        # =================================================
        # RULE 5: EC2 RIGHTSIZING
        # =================================================

        if service == "EC2" and cpu < 30:

            cost_saving = round(cost * 0.20, 2)
            carbon_saving = round(co2e * 0.15, 2)

            recommendations.append({
                "project": project,
                "priority": "Medium",
                "recommendation":
                    random.choice(AI_MESSAGES["ec2"]),
                "estimated_cost_saving": cost_saving,
                "estimated_co2_reduction": carbon_saving,
                "green_score_gain":
                    calculate_green_score_gain(
                        cost_saving,
                        carbon_saving
                    )
            })

        # =================================================
        # RULE 6: S3 OPTIMIZATION
        # =================================================

        if service == "S3" and storage > 500:

            cost_saving = round(cost * 0.10, 2)
            carbon_saving = round(co2e * 0.05, 2)

            recommendations.append({
                "project": project,
                "priority": "Low",
                "recommendation":
                    random.choice(AI_MESSAGES["s3"]),
                "estimated_cost_saving": cost_saving,
                "estimated_co2_reduction": carbon_saving,
                "green_score_gain":
                    calculate_green_score_gain(
                        cost_saving,
                        carbon_saving
                    )
            })

    return recommendations


# =====================================================
# STREAMLIT DISPLAY
# =====================================================

def display_recommendations(df):

    st.subheader("🤖 AI Sustainability Recommendations")

    recommendations = generate_recommendations(df)

    if len(recommendations) == 0:

        st.success(
            "No optimization opportunities detected."
        )
        return

    for rec in recommendations:

        st.info(
            f"""
### {rec['project']}

**Priority:** {rec['priority']}

**Recommendation:**
{rec['recommendation']}

💰 Estimated Cost Saving:
${rec['estimated_cost_saving']}

🌱 Estimated CO₂ Reduction:
{rec['estimated_co2_reduction']} kg

📈 Projected Green Score Gain:
+{rec['green_score_gain']}
"""
        )

    # Summary Metrics

    total_cost = sum(
        r["estimated_cost_saving"]
        for r in recommendations
    )

    total_carbon = sum(
        r["estimated_co2_reduction"]
        for r in recommendations
    )

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "Total Potential Cost Saving",
            f"${total_cost:,.2f}"
        )

    with c2:
        st.metric(
            "Total Potential CO₂ Reduction",
            f"{total_carbon:,.2f} kg"
        )


# =====================================================
# STANDALONE TEST MODE
# =====================================================

def main():

    st.title("GreenOps Recommendations")

    uploaded_file = st.file_uploader(
        "Upload Cloud Dataset",
        type=["csv"]
    )

    if uploaded_file:

        df = pd.read_csv(uploaded_file)

        display_recommendations(df)


if __name__ == "__main__":
    main()