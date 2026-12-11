from youtube_loader import load_youtube_transcript


url = "https://youtu.be/BVP1EDKb6_g"

result = load_youtube_transcript(url)

print("=" * 60)
print("🎥 YOUTUBE TRANSCRIPT")
print("=" * 60)

print("Video ID:", result["video_id"])
print("Transcript length:", len(result["transcript"]))

print("\nTranscript:")
print(result["transcript"][:1000])

print("=" * 60)