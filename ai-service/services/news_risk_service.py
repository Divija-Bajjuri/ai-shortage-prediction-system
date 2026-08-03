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
            "average_confidence": float,
            "highest_risk": float
        }
        """

        if not os.path.exists(self.csv_path):
            print("CSV file not found.")
            return {
                "news_risk_score": 0,
                "news_events_detected": 0,
                "average_confidence": 0,
                "highest_risk": 0
            }

        df = pd.read_csv(self.csv_path)

        if df.empty:
            print("CSV is empty.")
            return {
                "news_risk_score": 0,
                "news_events_detected": 0,
                "average_confidence": 0,
                "highest_risk": 0
            }

        # Convert to lowercase
        df["state"] = df["state"].fillna("").astype(str).str.lower()
        df["commodity"] = df["commodity"].fillna("").astype(str).str.lower()

        state = state.lower().strip()
        commodity = commodity.lower().strip()

        # Commodity mapping
        commodity_map = {
            "rice": "paddy",
            "paddy": "paddy",
            "wheat": "wheat",
            "fertilizer": "fertilizer",
            "petrol": "petrol",
            "diesel": "diesel",
            "lpg": "lpg",
            "medicine": "medicine"
        }

        commodity = commodity_map.get(commodity, commodity)

        # State matching
        if state == "india":
            state_filter = (
                df["state"].str.contains("india", na=False) |
                df["state"].str.contains("national", na=False)
            )
        else:
            state_filter = df["state"].str.contains(state, na=False)

        commodity_filter = df["commodity"].str.contains(commodity, na=False)

        filtered = df[state_filter & commodity_filter]

        print("\n========== MATCHED NEWS ==========")
        if filtered.empty:
            print("No matching news found.")
        else:
            print(filtered[["commodity", "state", "risk_score", "confidence"]])
        print("==================================\n")

        if filtered.empty:
            return {
                "news_risk_score": 0,
                "news_events_detected": 0,
                "average_confidence": 0,
                "highest_risk": 0
            }

        news_events = len(filtered)
        news_risk_score = filtered["risk_score"].mean()
        average_confidence = filtered["confidence"].mean()
        highest_risk = filtered["risk_score"].max()

        return {
            "news_risk_score": round(news_risk_score, 2),
            "news_events_detected": news_events,
            "average_confidence": round(average_confidence, 2),
            "highest_risk": round(highest_risk, 2)
        }


if __name__ == "__main__":

    service = NewsRiskService()

    result = service.get_news_risk(
    state="India",
    commodity="Fertilizer"
)

    print(result)