from agents.llm_agent import ask_llm
from agents.insight_agent import generate_insights
import re
import textwrap


def sanitize_code(llm_output):
    """
    Final hardened sanitizer for LLM-generated Pandas code.
    Handles:
    - Markdown & language tags
    - Indentation issues
    - Dataframe variable normalization
    - Column hallucination fixes
    - Correlation / heatmap overrides
    - Business insight routing
    """

    # Remove markdown fences
    if "```" in llm_output:
        llm_output = llm_output.split("```")[1]

    lines = llm_output.splitlines()
    cleaned_lines = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        # Remove language tags
        if stripped.lower() in ["python", "py"]:
            continue

        cleaned_lines.append(stripped)

    code = "\n".join(cleaned_lines)

    # Normalize dataframe variable names → df
    code = re.sub(r"\bdataset\b|\bdataframe\b|\bdata\b", "df", code)

    # 🔁 Column alias normalization (LLM hallucination guard)
    COLUMN_ALIASES = {
        "product_category": "category",
        "productcategory": "category",
        "subcategory": "sub_category",
        "sub-category": "sub_category",
        "orderpriority": "order_priority",
        "shipmode": "ship_mode",
    }

    for wrong, correct in COLUMN_ALIASES.items():
        code = re.sub(rf"\b{wrong}\b", correct, code)

    # 🚨 HARD OVERRIDE FOR BUSINESS SUMMARY / INSIGHTS
    if any(k in code.lower() for k in ["summarize", "key findings", "insight"]):
        return """
result = generate_insights(df)
"""

    # 🚨 HARD OVERRIDE FOR CORRELATION / HEATMAP
    if any(k in code.lower() for k in ["corr", "correlation", "heatmap"]):
        return """
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st

df_corr = df.select_dtypes(include='number').corr()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(df_corr, annot=True, cmap='coolwarm', ax=ax)

st.pyplot(fig)
result = "Correlation heatmap displayed successfully"
"""

    return textwrap.dedent(code)


def run_analysis(df, user_query):
    query = user_query.lower()

    # 🚨 INTENT-BASED OVERRIDE (MOST IMPORTANT FIX)
    if any(k in query for k in ["summarize", "key findings", "ins offered", "insight", "business insight"]):
        from agents.insight_agent import generate_insights
        return generate_insights(df), "Routed to insight_agent (intent-based)"

    prompt = f"""
You are a Python data analyst.

STRICT RULES:
- Return ONLY valid Python code
- NO explanations
- NO markdown
- NO comments
- Always use dataframe variable name: df
- Store final answer in variable named result

Dataset columns: {list(df.columns)}

User question:
{user_query}
"""

    raw_code = ask_llm(prompt)
    code = sanitize_code(raw_code)

    local_vars = {"df": df}

    try:
        exec(code, {}, local_vars)
        return local_vars.get("result", "No result produced"), code

    except Exception as e:
        return f"❌ Error executing generated code: {e}", code

