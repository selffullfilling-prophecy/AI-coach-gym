import asyncio
import sys
from taekwondo.analysis_service import analyze_taekwondo

def test():
    try:
        result = analyze_taekwondo('E:/work/vinuni/A20-App-032/data/tests/video_mon_sinh.mp4', 'E:/work/vinuni/A20-App-032/uploads')
        print("Success! Overall Similarity:", result.get("overall_similarity_pct"))
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test()
