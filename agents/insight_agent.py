def generate_insights(df):
    insights = []
    for col in df.select_dtypes(include=["int64", "float64"]).columns:
        insights.append(f"{col}: Mean={df[col].mean():.2f}, Std={df[col].std():.2f}")
    return insights
