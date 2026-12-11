# youtube_bridge.py

import re


def extract_video_id(youtube_url):
    """
    Extract YouTube video ID from common YouTube URL formats.
    """

    patterns = [
        r"(?:v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([a-zA-Z0-9_-]{11})",
    ]

    for pattern in patterns:
        match = re.search(pattern, youtube_url)

        if match:
            return match.group(1)

    raise ValueError(
        "Could not extract YouTube video ID from URL."
    )


def create_youtube_source(
    youtube_url,
    transcript
):
    """
    Convert YouTube Learning Agent output
    into ProcessPDF source format.
    """

    video_id = extract_video_id(youtube_url)

    if not transcript:
        raise ValueError(
            "YouTube transcript is empty."
        )

    source = {
        "source_type": "youtube",
        "title": f"YouTube Video - {video_id}",
        "url": youtube_url,
        "video_id": video_id,
        "content": transcript,
    }

    print("========================================")
    print("🎥 YOUTUBE SOURCE CREATED")
    print("========================================")
    print(f"Video ID: {video_id}")
    print(f"Transcript length: {len(transcript)}")
    print(f"URL: {youtube_url}")
    print("========================================")

    return source


def add_youtube_to_sources(
    existing_sources,
    youtube_url,
    transcript
):
    """
    Add YouTube knowledge to existing ProcessPDF sources.
    """

    youtube_source = create_youtube_source(
        youtube_url=youtube_url,
        transcript=transcript
    )

    sources = list(existing_sources or [])

    sources.append(youtube_source)

    print(
        f"📚 Total combined sources: {len(sources)}"
    )

    return sources