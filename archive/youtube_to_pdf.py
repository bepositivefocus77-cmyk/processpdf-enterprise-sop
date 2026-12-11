from youtube_loader import load_youtube_transcript
from youtube_bridge import create_youtube_source


YOUTUBE_URL = "https://youtu.be/BVP1EDKb6_g"


def get_youtube_processpdf_source(url):
    print("=" * 60)
    print("🎥 YOUTUBE → PROCESSPDF")
    print("=" * 60)

    # 1. Fetch transcript
    result = load_youtube_transcript(url)

    transcript = result["transcript"]

    print(f"✅ Transcript fetched: {len(transcript)} characters")

    # 2. Convert transcript into ProcessPDF source
    source = create_youtube_source(
        url,
        transcript
    )

    print("\n✅ YouTube source created")

    print("\n" + "=" * 60)
    print("📚 PROCESSPDF SOURCE")
    print("=" * 60)

    print("Source type:", source["source_type"])
    print("Video ID:", source["video_id"])
    print("URL:", source["url"])
    print("Content length:", len(source["content"]))

    return source


if __name__ == "__main__":

    youtube_source = get_youtube_processpdf_source(
        YOUTUBE_URL
    )

    print("\n✅ READY FOR TUTORIAL GENERATION")