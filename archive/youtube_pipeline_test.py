from youtube_loader import load_youtube_transcript
from youtube_bridge import create_youtube_source


def prepare_youtube_for_processpdf(youtube_url):
    print("=" * 60)
    print("🎥 YOUTUBE → PROCESSPDF")
    print("=" * 60)

    # 1. Fetch transcript
    result = load_youtube_transcript(youtube_url)

    transcript = result["transcript"]

    print(f"✅ Transcript fetched: {len(transcript)} characters")

    # 2. Convert to ProcessPDF source
    youtube_source = create_youtube_source(
        youtube_url,
        transcript
    )

    print("✅ Source converted for ProcessPDF")

    # 3. Return ProcessPDF-compatible source
    return youtube_source


if __name__ == "__main__":

    youtube_url = "https://youtu.be/BVP1EDKb6_g"

    source = prepare_youtube_for_processpdf(youtube_url)

    print("\n" + "=" * 60)
    print("📚 PROCESSPDF SOURCE READY")
    print("=" * 60)

    print("Source type:", source["source_type"])
    print("Video ID:", source["video_id"])
    print("URL:", source["url"])
    print("Content length:", len(source["content"]))

    print("\nFirst 500 characters:")
    print(source["content"][:500])

    print("\n✅ READY FOR NEXT PIPELINE STEP")