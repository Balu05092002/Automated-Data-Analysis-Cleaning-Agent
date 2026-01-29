import streamlit as st

def run_eda(df):
    st.write("Shape:", df.shape)
    st.write("Data Types")
    st.write(df.dtypes)
    st.write("Summary")
    st.write(df.describe())
