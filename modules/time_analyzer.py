from modules.cluster_activities import load_activity_data


def categorize_time_usage(days=1):             # today, to match the daily thresholds
    try:
        df = load_activity_data(days)
        if df.empty:
            return {"No Data": 0}
        df["category"] = df["category"].fillna("Other")
        minutes = df.groupby("category").size() * 5 / 60    # 5 seconds per sample
        return minutes.round(1).to_dict()
    except Exception as e:
        print(f"Error in categorize_time_usage: {e}")
        return {"Error": 0}