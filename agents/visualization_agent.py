import matplotlib.pyplot as plt
import streamlit as st

def plot_chart(df, column):
    fig, ax = plt.subplots()
    ax.plot(df[column])
    ax.set_title(f"{column} Trend")
    st.pyplot(fig)
