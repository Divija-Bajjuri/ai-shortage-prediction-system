import os
import pandas as pd

from google_news_service import get_google_news


SEARCH_QUERIES = [
    "India rice crop damage",
    "India rice production",
    "India wheat crop damage",
    "India wheat production",
    "India LPG supply shortage",
    "India diesel supply disruption",
    "India petrol shortage",
    "India fertilizer shortage",
    "India medicine shortage",
    "India flood crop damage",
    "India cyclone agriculture",
    "India drought agriculture",
    "India heavy rainfall agriculture",
    "India food supply chain disruption",
    "India warehouse food storage",
    "India transport disruption food",
    "India export ban rice",
    "India import food",
]

BLACKLIST = [
    "cricket",
    "ipl",
    "actor",
    "actress",
    "movie",
    "film",
    "fashion",
    "crypto",
    "bitcoin",
    "celebrity",
    "entertainment",
    "bollywood",
    "football",
    "tennis",
    "music",
    "tv",
    "series",
    "box office",
    "opinion",
    "editorial",
    "recipe",
"restaurant",
"festival",
"travel",
"sports",
"stock market",
"share market",
"startup",
"mobile",
"smartphone",
]

KEYWORDS = [
    "rice",
    "wheat",
    "lpg",
    "diesel",
    "petrol",
    "fertilizer",
    "medicine",
    "food",
    "crop",
    "agriculture",
    "farmer",
    "harvest",
    "yield",
    "flood",
    "cyclone",
    "drought",
    "rain",
    "monsoon",
    "supply",
    "shortage",
    "warehouse",
    "transport",
    "logistics",
    "export",
    "import",
]


def is_relevant(title):
    title = title.lower()

    if any(word in title for word in BLACKLIST):
        return False

    matches = sum(keyword in title for keyword in KEYWORDS)

    return matches >= 3


def collect_news():
    all_articles = []

    for query in SEARCH_QUERIES:
        print(f"Searching: {query}")
        articles = get_google_news(query)
        all_articles.extend(articles)

    df = pd.DataFrame(all_articles)

    if df.empty:
        print("No articles found.")
        return

    df.drop_duplicates(subset="link", inplace=True)

    df = df[df["title"].apply(is_relevant)]

    df = df.sort_values(by="published", ascending=False)

    os.makedirs("datasets", exist_ok=True)

    output_file = "datasets/news_articles.csv"

    df.to_csv(output_file, index=False)

    print(f"\nSaved {len(df)} articles")
    print(output_file)


if __name__ == "__main__":
    collect_news()