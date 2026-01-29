import pandas as pd

def generate_report(df):
    report = df.describe().to_csv()
    return report
