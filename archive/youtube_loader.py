from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url: str) -> str:
    """
    Extract the YouTube video ID from common YouTube URL formats.

    Supported:
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtube.com/watch?v=VIDEO_ID
    """

    if not url:
        raise ValueError("YouTube URL cannot be empty.")

    url = url.strip()

    # Short YouTube URL
    if "youtu.be/" in url:
        video_id = url.split("youtu.be/", 1)[1].split("?", 1)[0].split("&", 1)[0]

        if video_id:
            return video_id

    # Standard YouTube watch URL
    if "watch?v=" in url:
        video_id = url.split("watch?v=", 1)[1].split("&", 1)[0]

        if video_id:
            return video_id

    # YouTube Shorts
    if "youtube.com/shorts/" in url:
        video_id = (
            url.split("youtube.com/shorts/", 1)[1]
            .split("?", 1)[0]
            .split("&", 1)[0]
        )

        if video_id:
            return video_id

    # YouTube embed URL
    if "youtube.com/embed/" in url:
        video_id = (
            url.split("youtube.com/embed/", 1)[1]
            .split("?", 1)[0]
            .split("&", 1)[0]
        )

        if video_id:
            return video_id

    raise ValueError(f"Invalid YouTube URL: {url}")


def load_youtube_transcript(
    url: str,
    languages=("hi", "en", "fr", "es", "de", "pt"),
):
    """
    Fetch a YouTube transcript.

    The function:
    1. Extracts the YouTube video ID.
    2. Fetches an available transcript.
    3. Combines transcript snippets into one text string.
    4. Returns video metadata and transcript.

    Returns:
        dict:
        {
            "video_id": str,
            "url": str,
            "transcript": str
        }
    """

    # ---------------------------------------------------------
    # 1. Extract video ID
    # ---------------------------------------------------------

    video_id = extract_video_id(url)

    # ---------------------------------------------------------
    # 2. Create YouTube Transcript API client
    # ---------------------------------------------------------

    api = YouTubeTranscriptApi()

    # ---------------------------------------------------------
    # 3. Fetch transcript
    # ---------------------------------------------------------

    transcript = api.fetch(
        video_id,
        languages=list(languages),
    )

    # ---------------------------------------------------------
    # 4. Convert transcript snippets to plain text
    # ---------------------------------------------------------

    text = " ".join(
        item.text
        for item in transcript
    )

    text = text.strip()

    # ---------------------------------------------------------
    # 5. Validate transcript
    # ---------------------------------------------------------

    if not text:
        raise ValueError(
            f"YouTube transcript is empty for video: {video_id}"
        )

    # ---------------------------------------------------------
    # 6. Return structured YouTube source
    # ---------------------------------------------------------

    return {
        "video_id": video_id,
        "url": url,
        "transcript": text,
    }