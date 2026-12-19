
"""Streamlit dashboard for IAM login anomaly detection."""

import streamlit as st
import pandas as pd

from anomaly_detector import load_data, detect_anomalies, FEATURES
from gemini_analyzer import explain_anomalies


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Anomaly Detection Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Anomaly Detection Dashboard")

st.markdown(
    "Monitor login activity, identify unusual patterns, "
    "and investigate suspicious events using Machine Learning and Generative AI."
)

st.divider()


# --------------------------------------------------
# SIDEBAR CONFIGURATION
# --------------------------------------------------

st.sidebar.title("⚙️ Configuration")

uploaded_file = st.sidebar.file_uploader(
    "Upload Login Dataset",
    type=["csv"]
)

contamination = st.sidebar.slider(
    "Expected Anomaly Proportion",
    min_value=0.05,
    max_value=0.40,
    value=0.085,
    step=0.005
)

st.sidebar.caption(
    "Adjust the expected proportion of anomalies "
    "used by the Isolation Forest model."
)


# --------------------------------------------------
# LOAD DATA AND DETECT ANOMALIES
# --------------------------------------------------

try:

    data = (
        pd.read_csv(uploaded_file)
        if uploaded_file is not None
        else load_data()
    )

    missing = [column for column in FEATURES if column not in data.columns]

    if missing:
        st.error(f"Missing required dataset columns: {missing}")
        st.stop()

    results = detect_anomalies(
        data,
        contamination=contamination
    )

    anomalies = results[results["is_anomaly"]]
    normal_events = results[~results["is_anomaly"]]

    total_events = len(results)
    anomaly_count = len(anomalies)
    normal_count = len(normal_events)

    anomaly_percentage = (
        (anomaly_count / total_events) * 100
        if total_events else 0
    )


    # --------------------------------------------------
    # KPI METRICS
    # --------------------------------------------------

    st.subheader("📊 Security Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Login Events", total_events)
    c2.metric("Flagged Anomalies", anomaly_count)
    c3.metric("Normal Events", normal_count)
    c4.metric("Anomaly Rate", f"{anomaly_percentage:.1f}%")

    st.divider()


    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    overview_tab, events_tab, anomaly_tab, feature_tab, ai_tab = st.tabs(
        [
            "📈 Overview",
            "📋 Login Events",
            "🚨 Anomaly Analysis",
            "📊 Feature Analysis",
            "🤖 AI Investigation"
        ]
    )


    # --------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------

    with overview_tab:

        st.subheader("Login Activity Summary")

        left, right = st.columns(2)

        with left:
            st.markdown("**Normal vs Suspicious Events**")

            status_data = pd.DataFrame({
                "Event Type": ["Normal", "Anomalous"],
                "Count": [normal_count, anomaly_count]
            })

            st.bar_chart(
                status_data.set_index("Event Type")
            )

        with right:
            st.markdown("**Average Login Behaviour**")

            st.bar_chart(
                results[FEATURES].mean()
            )

        st.info(
            "Anomaly detection identifies unusual patterns. "
            "A flagged event does not automatically mean an account "
            "has been compromised."
        )


    # --------------------------------------------------
    # ALL LOGIN EVENTS
    # --------------------------------------------------

    with events_tab:

        st.subheader("All Processed Login Events")

        display_results = results.copy()

        display_results["Status"] = display_results[
            "is_anomaly"
        ].map({
            True: "Suspicious",
            False: "Normal"
        })

        display_results = display_results[
            ["Status"] + FEATURES
        ]

        st.dataframe(
            display_results,
            use_container_width=True,
            hide_index=True
        )

        csv_data = display_results.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Login Report",
            data=csv_data,
            file_name="iam_login_analysis.csv",
            mime="text/csv"
        )


    # --------------------------------------------------
    # ANOMALY ANALYSIS
    # --------------------------------------------------

    with anomaly_tab:

        st.subheader("🚨 Suspicious Login Events")

        if anomalies.empty:

            st.success(
                "No login events were flagged with the current settings."
            )

        else:

            st.warning(
                f"{anomaly_count} suspicious login events detected."
            )

            st.dataframe(
                anomalies[FEATURES],
                width="stretch",
                hide_index=True
            )

            anomaly_csv = anomalies[FEATURES].to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Download Anomaly Records",
                data=anomaly_csv,
                file_name="iam_anomaly_records.csv",
                mime="text/csv"
            )


    # --------------------------------------------------
    # FEATURE ANALYSIS
    # --------------------------------------------------

    with feature_tab:

        st.subheader("Login Behaviour Analysis")

        st.markdown(
            "Explore average values for the features used "
            "by the anomaly detection model."
        )

        feature_means = results[FEATURES].mean()

        st.bar_chart(feature_means)

        st.markdown("**Feature Statistics**")

        st.dataframe(
            results[FEATURES].describe().T,
            use_container_width=True
        )


    # --------------------------------------------------
    # GEMINI AI INVESTIGATION
    # --------------------------------------------------

    with ai_tab:

        st.subheader("🤖 AI-Assisted Investigation")

        st.markdown(
            "Use Gemini to generate investigation notes "
            "for the login events flagged by the ML model."
        )

        if anomalies.empty:

            st.info(
                "No anomalous events are available for AI analysis."
            )

        else:

            st.write(
                f"Available suspicious events: {anomaly_count}"
            )

            if st.button(
                "Analyze with Gemini",
                type="primary"
            ):

                with st.spinner(
                    "Gemini is analyzing suspicious login activity..."
                ):

                    try:

                        explanation = explain_anomalies(
                            anomalies[FEATURES]
                        )

                        st.markdown("### Investigation Notes")
                        st.markdown(explanation)

                    except Exception:

                        st.warning(
                            "Gemini analysis could not be completed. "
                            "Your ML anomaly detection results are "
                            "still available."
                        )


    # --------------------------------------------------
    # SECURITY DISCLAIMER
    # --------------------------------------------------

    st.divider()

    st.caption(
        "Security Notice: Machine Learning anomaly flags are "
        "investigation signals, not proof of account compromise. "
        "Validate findings against authoritative identity-provider logs."
    )


except Exception as exc:

    st.error(
        f"Unable to process the dataset: {exc}"
    )
