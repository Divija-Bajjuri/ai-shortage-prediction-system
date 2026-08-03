import os
import json
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash"

PROMPT = """
You are an AI assistant for India's Essential Commodity Early Warning System.

Extract information from the news article.

Return ONLY valid JSON in this format.

{
    "commodity":"",
    "state":"",
    "event":"",
    "severity":"",
    "risk_score":0,
    "confidence":0,
    "summary":""
}
"""


def analyze_article(title, summary):

    response = client.models.generate_content(
        model=MODEL,
        contents=f"""
{PROMPT}

Title:
{title}

Summary:
{summary}
"""
    )

    text = response.text.strip()

    # Remove markdown if Gemini returns it
    if text.startswith("```"):
        text = (
            text.replace("```json", "")
            .replace("```", "")
            .strip()
        )

    result = json.loads(text)

    # Normalize confidence to 0-100
    confidence = result.get("confidence", 0)

    try:
        confidence = float(confidence)
    except:
        confidence = 0

    if confidence <= 1:
        confidence *= 100

    result["confidence"] = round(confidence, 2)

    return result


def analyze_news():

    df = pd.read_csv("datasets/news_articles.csv")

    results = []

    for index, row in df.iterrows():

        print(f"Analyzing {index+1}/{len(df)}")

        try:

            result = analyze_article(
                row.get("title", ""),
                row.get("summary", "")
            )

            result["title"] = row.get("title", "")
            result["link"] = row.get("link", "")

            results.append(result)

        except Exception as e:

            print(f"Skipped article {index+1}: {e}")

    output = pd.DataFrame(results)

    os.makedirs("datasets", exist_ok=True)

    output.to_csv(
        "datasets/analyzed_news.csv",
        index=False
    )

    print("\nDone")
    print(f"Saved {len(output)} analyzed articles.")


if __name__ == "__main__":
    analyze_news()