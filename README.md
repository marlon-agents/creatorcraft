# creatorcraft

An agent skill that makes short vertical videos with a virtual presenter and motion-graphic effects around it. A side panel ("NESTE VÍDEO") lists the effect on screen.

Batch 1: orbit ring, post wall, comment drop, voice note, impact frame, press-front text.

Python (Pillow, numpy) draws the frames and ffmpeg encodes them.

    python batch1.py portrait.png voice.wav out.mp4

The presenter is labeled as an AI character. Nothing is published automatically.

MIT

## Demo

[Watch the batch 1 demo video](examples/demo-batch1.mp4) with the virtual presenter and all six batch 1 effects.
