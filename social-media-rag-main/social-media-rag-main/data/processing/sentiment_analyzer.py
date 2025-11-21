# data/processing/sentiment_analyzer.py

from typing import List, Dict
from textstat import flesch_reading_ease

def analyze_sentiment(posts: List[Dict]) -> List[Dict]:
    for p in posts:
        if "sentiment_hint" in p:
            p["sentiment"] = p.pop("sentiment_hint")
            continue

        score = flesch_reading_ease(p["text"])
        if score >= 60:
            p["sentiment"] = "positive"
        elif score >= 45:
            p["sentiment"] = "neutral"
        else:
            p["sentiment"] = "negative"
    return posts
