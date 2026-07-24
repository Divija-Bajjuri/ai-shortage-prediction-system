import os
import pandas as pd

def calculate_composite_risk(news_csv="datasets/analyzed_news.csv", output_csv="datasets/state_commodity_risk.csv"):
    if not os.path.exists(news_csv):
        print(f"❌ File not found: {news_csv}")
        return

    df = pd.read_csv(news_csv)
    if df.empty:
        print("⚠️ No news signals found.")
        return

    # Filter out entries with invalid commodity or low severity
    df = df[df["commodity"] != "Unknown"]

    # Calculate average severity and count of disruption events per state and commodity
    summary = df.groupby(["state", "commodity"]).agg(
        total_events=("severity_score", "count"),
        avg_severity=("severity_score", "mean"),
        max_severity=("severity_score", "max")
    ).reset_index()

    # Calculate composite news risk score (normalized to 0-100)
    # Risk Formula = (Avg Severity * 15) + (Total Events * 5) [Capped at 100]
    summary["news_risk_score"] = (summary["avg_severity"] * 15) + (summary["total_events"] * 5)
    summary["news_risk_score"] = summary["news_risk_score"].clip(upper=100).round(2)

    # Classify Risk Tier
    def assign_tier(score):
        if score >= 70:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        else:
            return "LOW"

    summary["risk_level"] = summary["news_risk_score"].apply(assign_tier)

    # Save aggregated signals
    os.makedirs("datasets", exist_ok=True)
    summary.to_csv(output_csv, index=False)

    print("\n--- Aggregated State & Commodity Risk Summary ---")
    print(summary.to_string(index=False))
    print(f"\n✅ Aggregated risk scores saved to: {output_csv}")

    return summary

if __name__ == "__main__":
    calculate_composite_risk()