import os
import pandas as pd


class NewsRiskService:
    def __init__(self, csv_path="datasets/analyzed_news.csv"):
        self.csv_path = csv_path

    def get_news_risk(self, state: str, commodity: str):
        """
        Returns:
        {
            "news_risk_score": float,
            "news_events_detected": int,
            "average_severity": float,
            "highest_severity": int,
            "supply_impact": str
        }
        """

        # CSV not found
        if not os.path.exists(self.csv_path):
            return {
                "news_risk_score": 0,
                "news_events_detected": 0,
                "average_severity": 0,
                "highest_severity": 0,
                "supply_impact": "Unknown"
            }

        df = pd.read_csv(self.csv_path)

        if df.empty:
            return {
                "news_risk_score": 0,
                "news_events_detected": 0,
                "average_severity": 0,
                "highest_severity": 0,
                "supply_impact": "Unknown"
            }

        # Convert to lowercase for matching
        df["state"] = df["state"].fillna("").str.lower()
        df["commodity"] = df["commodity"].fillna("").str.lower()

        state = state.lower()
        commodity = commodity.lower()

        # Filter matching rows
        filtered = df[
            (df["state"].str.contains(state, na=False))
            &
            (df["commodity"].str.contains(commodity, na=False))
        ]

        # No matching news
        if filtered.empty:
            return {
                "news_risk_score": 0,
                "news_events_detected": 0,
                "average_severity": 0,
                "highest_severity": 0,
                "supply_impact": "Low"
            }

        news_events = len(filtered)

        avg_severity = filtered["severity_score"].mean()

        max_severity = filtered["severity_score"].max()

        # Convert severity (1-5) into risk score (0-100)
        news_risk_score = (avg_severity / 5) * 100

        # Most common supply impact
        supply_impact = (
            filtered["supply_impact"]
            .mode()
            .iloc[0]
            if not filtered["supply_impact"].mode().empty
            else "Low"
        )

        return {
            "news_risk_score": round(news_risk_score, 2),
            "news_events_detected": news_events,
            "average_severity": round(avg_severity, 2),
            "highest_severity": int(max_severity),
            "supply_impact": supply_impact
        }


# Standalone test
if __name__ == "__main__":
    service = NewsRiskService()

    result = service.get_news_risk(
        state="Maharashtra",
        commodity="Petrol"
    )

    print(result)