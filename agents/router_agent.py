def route_query(query):
    query = query.lower()

    if "eda" in query:
        return "eda"
    if "plot" in query or "chart" in query:
        return "visual"
    if "insight" in query:
        return "insight"
    if "clean" in query:
        return "clean"
    return "analysis"
