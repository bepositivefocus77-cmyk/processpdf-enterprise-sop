from typing import Dict, Any


def create_topic_input(topic: str, query: str = "") -> Dict[str, Any]:
    """
    Create ProcessPDF input from a normal topic.
    """

    topic = topic.strip()
    query = query.strip()

    if not topic:
        raise ValueError("Topic cannot be empty.")

    if not query:
        query = f"Create a beginner-friendly tutorial about {topic}."

    return {
        "source_type": "topic",
        "topic": topic,
        "query": query,
        "user_request": f"Topic: {topic}\nRequest: {query}",
        "source_url": "",
        "raw_text": "",
        "youtube_url": "",
        "youtube_transcript": "",
    }


def create_youtube_input(
    youtube_url: str,
    query: str = ""
) -> Dict[str, Any]:
    """
    Create ProcessPDF input from a YouTube URL.
    """

    youtube_url = youtube_url.strip()
    query = query.strip()

    if not youtube_url:
        raise ValueError("YouTube URL cannot be empty.")

    if not query:
        query = "Create a beginner-friendly tutorial based on this video."

    return {
        "source_type": "youtube",
        "topic": "",
        "query": query,
        "user_request": f"YouTube video: {youtube_url}\nRequest: {query}",
        "source_url": youtube_url,
        "raw_text": "",
        "youtube_url": youtube_url,
        "youtube_transcript": "",
    }