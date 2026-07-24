import feedparser
import pandas as pd
import os

RSS_URL = (
    "https://news.google.com/rss/search?"
    "q=India+food+OR+rice+OR+wheat+OR+LPG+OR+diesel+OR+petrol+OR+fertilizer"
    "&hl=en-IN"
    "&gl=IN"
    "&ceid=IN:en"
)


def get_google_news():
    """
    Fetch latest Google News articles related to essential commodities.
    Save them into datasets/news_articles.csv.
    """

    feed = feedparser.parse(RSS_URL)

    articles = []

    for entry in feed.entries:

        articles.append({
            "title": entry.get("title", ""),
            "source": entry.get("source", {}).get("title", "Unknown")
                      if isinstance(entry.get("source"), dict)
                      else "Unknown",
            "published": entry.get("published", ""),
            "summary": entry.get("summary", ""),
            "link": entry.get("link", "")
        })

    # Convert to DataFrame
    df = pd.DataFrame(articles)

    # Remove duplicate articles
    if not df.empty:
        df.drop_duplicates(subset="link", inplace=True)

    # Create datasets folder if it doesn't exist
    os.makedirs("datasets", exist_ok=True)

    # Save CSV
    csv_path = "datasets/news_articles.csv"
    df.to_csv(csv_path, index=False)

    print(f"\n✅ Saved {len(df)} articles")
    print(f"📁 File saved to: {csv_path}")

    return {
        "success": True,
        "count": len(df),
        "articles": df.to_dict(orient="records")
    }


if __name__ == "__main__":

    news = get_google_news()

    if news["success"]:

        print("\nLatest Articles\n")

        for article in news["articles"]:

            print("-" * 80)
            print(article["title"])
            print(article["source"])
            print(article["published"])
            print(article["link"])

    else:

        print(news)