import streamlit as st

from agents.data_agent import load_csv
from agents.router_agent import route_query
from agents.cleaning_agent import clean_data
from agents.analysis_agent import run_analysis
from agents.visualization_agent import plot_chart
from agents.eda_agent import run_eda
from agents.insight_agent import generate_insights
from reports.report_generator import generate_report


st.set_page_config(layout="wide")
st.title("🤖 AI Data Analysis Agent")


if "history" not in st.session_state:
    st.session_state.history = []


# ------------------ CSV Upload ------------------
st.sidebar.header("📂 Upload CSV")
file = st.sidebar.file_uploader("Upload CSV", type="csv")

df = None
if file:
    df = load_csv(file)


# ------------------ Main UI ------------------
if df is not None:
    st.subheader("📄 Dataset Preview")
    st.dataframe(df.head())

    query = st.text_input("Ask your question")

    if query:
        st.session_state.history.append(query)
        action = route_query(query)

        if action == "clean":
            df = clean_data(df)
            st.success("✅ Data cleaned successfully")
            st.dataframe(df.head())

        elif action == "eda":
            st.subheader("📊 Exploratory Data Analysis")
            run_eda(df)

        elif action == "visual":
            numeric_cols = df.select_dtypes(include="number").columns
            if numeric_cols.empty:
                st.warning("⚠ No numeric columns available.")
            else:
                col = st.selectbox("Select numeric column", numeric_cols)
                plot_chart(df, col)

        elif action == "insight":
            st.subheader("🧠 Key Insights")
            insights = generate_insights(df)
            for ins in insights:
                st.write("•", ins)

        else:
            result, code = run_analysis(df, query)

            st.subheader("🧠 Generated Code")
            st.code(code, language="python")

            st.subheader("📊 Result")
            if isinstance(result, list):
                for r in result:
                    st.write("•", r)
            elif hasattr(result, "head"):
                st.dataframe(result)
            else:
                st.write(result)


    st.sidebar.subheader("🕘 Query History")
    for q in st.session_state.history:
        st.sidebar.write("•", q)

    if st.sidebar.button("📥 Download Report"):
        report = generate_report(df)
        st.sidebar.download_button(
            "Download CSV Report",
            report,
            file_name="analysis_report.csv",
            mime="text/csv"
        )
