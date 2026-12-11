import asyncio, sys, os
import edge_tts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES

OUT = sys.argv[1]

async def main():
    os.makedirs(OUT, exist_ok=True)
    for i, line in enumerate(LINES):
        c = edge_tts.Communicate(line, "hi-IN-MadhurNeural", rate="-8%", pitch="-4Hz")
        await c.save(os.path.join(OUT, f"line{i}.mp3"))
        print("ok", i)

asyncio.run(main())
