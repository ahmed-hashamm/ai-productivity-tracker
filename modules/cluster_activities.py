import sqlite3
import time

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from modules.paths import default_db_path


def load_activity_data(days=7):
    conn = sqlite3.connect(default_db_path())
    df = pd.read_sql(
        "SELECT * FROM activities WHERE timestamp > ?",
        conn,
        params=(time.time() - days * 86400,),
    )
    conn.close()
    return df


def cluster_activities(days=7):
    df = load_activity_data(days)
    if len(df) < 3:                        # not enough data to cluster
        df["cluster"] = 0
        return df

    df["hour"] = pd.to_datetime(df["timestamp"], unit="s").dt.hour
    df["app_frequency"] = df["app"].map(df["app"].value_counts())

    n_unique = len(df[["hour", "app_frequency"]].drop_duplicates())
    if n_unique < 2:
        df["cluster"] = 0
        return df

    X = StandardScaler().fit_transform(df[["hour", "app_frequency"]].values)   # equal weight
    df["cluster"] = KMeans(n_clusters=min(3, n_unique), n_init=10, random_state=42).fit_predict(X)
    return df


