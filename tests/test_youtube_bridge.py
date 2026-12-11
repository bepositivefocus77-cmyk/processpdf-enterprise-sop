from youtube_loader import load_youtube_transcript
from youtube_bridge import create_youtube_source


youtube_url = "https://youtu.be/BVP1EDKb6_g"


# 1. Load transcript
result = load_youtube_transcript(youtube_url)

transcript = result["transcript"]


# 2. Convert transcript into ProcessPDF source
youtube_source = create_youtube_source(
    youtube_url,
    transcript
)


print("=" * 60)
print("🎥 YOUTUBE SOURCE CREATED")
print("=" * 60)

print("Source type:", youtube_source["source_type"])
print("Video ID:", youtube_source["video_id"])
print("URL:", youtube_source["url"])

print("\nTranscript:")
print(youtube_source["content"][:1000])

print("=" * 60)