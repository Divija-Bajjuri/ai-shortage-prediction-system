import requests
import os
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

NEWS_API_KEY = os.getenv("NEWS_API_KEY")


def get_latest_news():

    query = (
    "("
    "rice OR wheat OR LPG OR diesel OR petrol OR fertilizer OR medicine"
    ") AND ("
    "shortage OR supply OR disruption OR flood OR cyclone OR drought "
    "OR heavy rain OR landslide OR transport OR logistics "
    "OR export OR import OR warehouse OR inventory "
    "OR production OR crop damage OR food security"
    ")"
       )

    url = (
        "https://newsapi.org/v2/everything?"
        f"q={query}"
        "&language=en"
        "&sortBy=publishedAt"
        "&pageSize=20"
        f"&apiKey={NEWS_API_KEY}"
    )

    try:

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        headlines = []
        IMPORTANT_KEYWORDS = [

    "shortage",
    "supply",
    "disruption",
    "cyclone",
    "flood",
    "drought",
    "heavy rain",
    "crop",
    "agriculture",
    "fertilizer",
    "medicine",
    "lpg",
    "diesel",
    "petrol",
    "food",
    "rice",
    "wheat",
    "warehouse",
    "inventory",
    "transport",
    "logistics",
    "production",
    "export",
    "import",
    "price",
    "fuel"

]

        for article in data.get("articles", []):

            title = article.get("title", "")

            title_lower = title.lower()

            if not any(word in title_lower for word in IMPORTANT_KEYWORDS):
               continue

        headlines.append({
        "title": title,
        "source": article.get("source", {}).get("name"),
        "published": article.get("publishedAt"),
        "url": article.get("url")
    })

        return {
            "success": True,
            "count": len(headlines),
            "articles": headlines
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


if __name__ == "__main__":

    news = get_latest_news()

    if news["success"]:

        print(f"\nFetched {news['count']} articles\n")

        for article in news["articles"]:

            print("-" * 80)
            print(article["title"])
            print(article["source"])
            print(article["published"])
            print(article["url"])

    else:

        print(news)