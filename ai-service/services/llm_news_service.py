import os
import json
import time
import re
import pandas as pd
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Ensure your valid API key is set here
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyCnKM9ND2yMvpzd_Zi2O0mKJfxDpC4vxd8")

class NewsAnalysis(BaseModel):
    state: str = Field(description="State in India affected, or 'Pan-India' or 'Unknown'")
    commodity: str = Field(description="Specific commodity affected like Rice, LPG, Diesel, Wheat, Petrol, etc.")
    disaster_or_event: str = Field(description="Cause like Flood, War, Price Hike, Supply Chain, Policy Change, None")
    severity_score: int = Field(description="Severity score from 1 (minor) to 5 (critical)")
    supply_impact: str = Field(description="Expected impact on supply: High, Medium, Low, or None")

INDIAN_STATES = [
    "Telangana", "Andhra Pradesh", "Kerala", "Maharashtra", "Tamil Nadu", 
    "Karnataka", "Delhi", "Punjab", "Gujarat", "West Bengal", "Uttar Pradesh",
    "Bihar", "Rajasthan", "Haryana", "Odisha", "Assam"
]

def fallback_extract(title, summary):
    """Rule-based extractor used if API quota/rate limit is reached."""
    text = f"{title} {summary}".lower()
    
    # State detection
    found_state = "Pan-India"
    for st in INDIAN_STATES:
        if st.lower() in text:
            found_state = st
            break

    # Commodity detection
    if "lpg" in text or "cooking gas" in text:
        commodity = "LPG"
    elif "rice" in text or "paddy" in text:
        commodity = "Rice"
    elif "petrol" in text:
        commodity = "Petrol"
    elif "diesel" in text:
        commodity = "Diesel"
    elif "wheat" in text:
        commodity = "Wheat"
    elif "fertilizer" in text:
        commodity = "Fertilizer"
    else:
        commodity = "Food"

    # Event / Disaster detection
    if "flood" in text or "rain" in text or "monsoon" in text:
        event = "Flood/Weather"
        severity = 4
        impact = "High"
    elif "war" in text or "conflict" in text or "attack" in text or "iran" in text:
        event = "Geopolitical War"
        severity = 5
        impact = "High"
    elif "price" in text or "rate" in text or "hike" in text or "cost" in text:
        event = "Price Hike"
        severity = 3
        impact = "Medium"
    elif "protest" in text or "strike" in text:
        event = "Protest/Strike"
        severity = 3
        impact = "Medium"
    elif "supply" in text or "stuck" in text or "shortage" in text or "disrupt" in text:
        event = "Supply Chain Disruption"
        severity = 4
        impact = "High"
    else:
        event = "Policy/General"
        severity = 2
        impact = "Low"

    return {
        "state": found_state,
        "commodity": commodity,
        "disaster_or_event": event,
        "severity_score": severity,
        "supply_impact": impact
    }

def analyze_news_articles(input_csv="datasets/news_articles.csv", output_csv="datasets/analyzed_news.csv"):
    if not os.path.exists(input_csv):
        print(f"❌ Error: {input_csv} does not exist. Run google_news_service.py first.")
        return

    df = pd.read_csv(input_csv)
    if df.empty:
        print("⚠️ No articles found to analyze.")
        return

    client = None
    use_api = True

    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        try:
            client = genai.Client(api_key=GEMINI_API_KEY)
        except Exception as e:
            print(f"⚠️ Could not initialize Gemini Client ({e}). Switching to Fallback NLP.")
            use_api = False
    else:
        print("⚠️ No API key set. Running in Fallback Rule-Based NLP Mode.")
        use_api = False

    results = []
    print(f"🤖 Processing {len(df)} news articles for risk intelligence...\n")

    # List of candidate models to try
    candidate_models = ["gemini-2.0-flash", "gemini-2.5-flash"]
    active_model = candidate_models[0]

    for idx, row in df.iterrows():
        title = row.get("title", "")
        summary = row.get("summary", "")
        text_to_analyze = f"Title: {title}\nSummary: {summary}"

        parsed_data = None

        if use_api and client:
            prompt = f"""
            Analyze the following news item from India regarding essential commodities:
            {text_to_analyze}

            Extract the structured risk information strictly according to the schema.
            """

            for model_name in candidate_models:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=NewsAnalysis,
                        ),
                    )
                    parsed_data = json.loads(response.text)
                    active_model = model_name
                    time.sleep(4)  # Rate limit wait
                    break
                except Exception as e:
                    err = str(e)
                    if "429" in err or "RESOURCE_EXHAUSTED" in err or "quota" in err.lower():
                        # If quota exhausted for API, switch to rule-based fallback permanently for remaining
                        print(f"⚠️ Gemini API Quota Limit reached ({model_name}). Switching remaining articles to Fallback Engine.")
                        use_api = False
                        break
                    else:
                        continue

        # If API failed or quota was reached, run fallback extractor
        if not parsed_data:
            parsed_data = fallback_extract(title, summary)

        results.append({
            "title": title,
            "source": row.get("source", ""),
            "published": row.get("published", ""),
            "link": row.get("link", ""),
            "state": parsed_data.get("state", "Pan-India"),
            "commodity": parsed_data.get("commodity", "Food"),
            "disaster_or_event": parsed_data.get("disaster_or_event", "General"),
            "severity_score": parsed_data.get("severity_score", 1),
            "supply_impact": parsed_data.get("supply_impact", "Low")
        })

        print(f"[{idx+1}/{len(df)}] Extracted: {title[:45]}... -> {parsed_data.get('commodity')} | {parsed_data.get('state')} | Severity: {parsed_data.get('severity_score')}")

    output_df = pd.DataFrame(results)
    os.makedirs("datasets", exist_ok=True)
    output_df.to_csv(output_csv, index=False)
    print(f"\n✅ Success! Saved {len(output_df)} risk signals to: {output_csv}")

if __name__ == "__main__":
    analyze_news_articles()