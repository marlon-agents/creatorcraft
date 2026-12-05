---
name: creatorcraft
description: A virtual presenter that explains a topic on camera, with animated effects around it (orbit ring, post wall, falling comments, voice note, impact frame, press-front text) and a side panel listing the effects used in the video. Use when asked to make a short vertical explainer video with a virtual creator and motion-graphic effects.
---

# creatorcraft

1. Write the script: one sentence per effect, about 4 s each. Portuguese by default, match the creator's language.
2. Generate ONE portrait of the presenter on a flat plain background and keep it. Never regenerate the face between videos.
3. Generate the narration as a WAV.
4. Render: `python batch1.py portrait.png voice.wav out.mp4`
   Single effects: `python orbit.py ...`, `python widgets.py ...`.
5. Look at sampled frames before showing anything. Show the creator the video. Publish nothing without their approval.

The presenter is an AI character. Keep the "personagem de IA" label on screen.

## Effects in batch 1
Orbit ring, post wall (behind the person), comment drop, voice note, impact frame, press-front text.

## Limits
Mouth animation is a drawn overlay (2D avatar look). The person cutout works on flat backgrounds only.
