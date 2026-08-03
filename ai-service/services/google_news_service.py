import feedparser

BASE_URL = (
    "https://news.google.com/rss/search?"
    "q={query}"
    "&hl=en-IN"
    "&gl=IN"
    "&ceid=IN:en"
)


def get_google_news(query):

    rss_url = BASE_URL.format(query=query.replace(" ", "+"))

    feed = feedparser.parse(rss_url)

    articles = []

    for entry in feed.entries[:10]:

        articles.append({
            "title": entry.get("title", ""),
            "source": entry.get("source", {}).get("title", "Unknown")
                if isinstance(entry.get("source"), dict)
                else "Unknown",
            "published": entry.get("published", ""),
            "summary": entry.get("summary", ""),
            "link": entry.get("link", ""),
            "query": query
        })

    return articles