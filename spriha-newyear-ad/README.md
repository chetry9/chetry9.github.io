# Spriha Education Care: New Year 2027 / Class 8 Admission Reel

**Concept:** the planner for the New Year.
- 2026 turns into 2027 as the clock strikes 12.
- The New Year goals and checklist are Spriha's three strengths.
- The January 2027 calendar announces "ভর্তি চলছে".
- The CTA comes last.

## Deliverables (`deliverables/`)
| File | Spec |
|---|---|
| `Spriha_NewYear_Class8_Ad_1080x1920_30fps.mp4` | 1080×1920, 30 fps, H.264, AAC 48 kHz, ~32 s, -14 LUFS |
| `Spriha_NewYear_Reel_Cover_1080x1920.png` | Reel cover (the 2027 reveal with fireworks) |
| `Spriha_NewYear_Admission_Screen_1080x1920.png` | Final admission screen |

## Timeline (video time; the voice-over starts at 0.2 s)
| Time | Voice-over | Picture |
|---|---|---|
| 0.2–4.1 | ২০২৬ শেষ হতে চলেছে… | Clock hands sweep to 12. The geometric "2026" is built from segments. |
| 4.0–6.4 | নতুন বছর মানেই নতুন ক্লাস! | The 6 bursts apart and the gold 7 lands, followed by a flash and fireworks. |
| 6.7–9.1 | নতুন বছরের শুরুটা হোক সঠিক প্রস্তুতিতে। | 2027 flies up into a badge. The planner rises in and "২০২৭-এর লক্ষ্য" is handwritten. |
| 9.4–11.5 | Class 8-এর ভিত গড়ার এখনই সময়। | "Class 8" is written large with a yellow highlighter swipe. |
| 11.5–13.2 | স্পৃহা এডুকেশন কেয়ারে — | The page turns to the branded "2027 CHECKLIST" page. |
| 13.5–18.4 | এক ব্যাচে সর্বোচ্চ ২০ জন, BUET ও মেডিকেলের মেন্টর, আর জুনিয়র বৃত্তির প্রস্তুতি। | Each line writes in and gets a tick as it is spoken (13.5 / 15.25 / 17.0). |
| 18.7–22.5 | Class 8 New Batch শুরু January 2027। ভর্তি চলছে! | The January 2027 calendar drops in and swings. 1 January is circled, then the "ভর্তি চলছে!" stamp lands with fireworks. |
| 22.6–29.6 | আজই কল করুন — ০১৩৪১-৬২৯৪৭৫। স্পৃহা এডুকেশন কেয়ার, উত্তরা। | Final card: logo hexagon and HAPPY NEW YEAR 2027. The phone number reveals digit by digit as it is read, then the address and tagline appear. |
| 29.6–32.2 | — | The final card holds while the music resolves. |

## Source (`source/`)
- `index.html` contains the whole animation. Open it as `?t=<sec>` to see a single frame.
- `audio/sound_design.py` holds the original music and SFX.
- `audio/mix.sh` does ducking and loudness.
- `scripts/` holds render, preview and stills.

Re-render: serve `source/` on port 8767, then run:
1. `node scripts/render.js out.mp4`
2. `python3 audio/sound_design.py <dir>`
3. `audio/mix.sh ...`
4. Mux with ffmpeg, the same way as `../spriha-class8-ad/README.md`.
