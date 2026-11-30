import os

import pandas as pd
import streamlit as st

from config.settings import DASH_PATH, FULL_PATH


@st.cache_data
def load_data():
    df_dash = pd.read_csv(DASH_PATH) if os.path.exists(DASH_PATH) else None
    df_full = pd.read_csv(FULL_PATH) if os.path.exists(FULL_PATH) else None

    for df in [df_dash, df_full]:
        if df is not None and "Unnamed: 0" in df.columns:
            df.drop(columns=["Unnamed: 0"], inplace=True)

    return df_dash, df_full