from youtube_loader import load_youtube_transcript
from youtube_bridge import create_youtube_source


def youtube_to_processpdf(youtube_url):
    """
    Load a YouTube video and convert it into
    a ProcessPDF-compatible source.
    """

    print("=" * 60)
    print("🎥 PROCESSING YOUTUBE VIDEO")
    print("=" * 60)

    # Step 1: Get transcript
    result = load_youtube_transcript(youtube_url)

    transcript = result["transcript"]

    print(f"✅ Transcript fetched: {len(transcript)} characters")

    # Step 2: Create ProcessPDF source
    source = create_youtube_source(
        youtube_url,
        transcript
    )

    print("✅ YouTube source created")

    return source


if __name__ == "__main__":

    url = "https://youtu.be/BVP1EDKb6_g"

    source = youtube_to_processpdf(url)

    print("\nSOURCE READY FOR PROCESSPDF")
    print("-" * 60)

    print("Type:", source["source_type"])
    print("Video ID:", source["video_id"])
    print("URL:", source["url"])
    print("Content length:", len(source["content"]))