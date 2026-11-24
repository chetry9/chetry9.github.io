# Spriha Education Care — Class 8 New Batch Reel

**ভিত্তি মজবুত তো, ভবিষ্যৎ এগিয়ে যাবে!**

## Deliverables (`deliverables/`)
| File | Spec |
|---|---|
| `Spriha_Class8_Ad_1080x1920_30fps.mp4` | Final ad: 1080×1920, 30 fps, H.264 (High, yuv420p), AAC 48 kHz 256 kbps, 42.5 s, -14 LUFS |
| `Spriha_Class8_Reel_Cover_1080x1920.png` | Facebook/Instagram Reel cover. Key text sits inside the 4:5 grid crop. |
| `Spriha_Class8_Admission_Screen_1080x1920.png` | Final admission screen as a still |

The editing timeline is in `TIMELINE.md`.

## Text in the video (all live text layers; no text is baked into images)
- Class 8-এ উঠছে তোমার সন্তান? / নতুন ক্লাসের প্রস্তুতি কি শুরু হয়েছে?
- নতুন ক্লাস • নতুন চ্যালেঞ্জ / প্রস্তুতি শুরু হোক এখন থেকেই! / মজবুত Foundation
- এক ব্যাচে সর্বোচ্চ ২০ জন · BUET ও মেডিকেলের মেন্টর · জুনিয়র বৃত্তির প্রস্তুতি
- সন্তানের শেখার পথে সঠিক দিকনির্দেশনা।
- SPRIHA EDUCATION CARE · CLASS 8 · NEW BATCH · JANUARY 2027 · ভর্তি চলছে
- আজই ভর্তি সম্পর্কে জানতে যোগাযোগ করুন · **01341-629475**
- সেক্টর-০৬, রোড-১০, হাউজ-৩৪, উত্তরা, ঢাকা · স্থির লক্ষ্যে সুনিশ্চিত যাত্রা...

The video adds no deadlines, discounts, results, testimonials, rankings or guarantees. It uses no BUET or medical-college logos and no teacher photos.

## Source (`source/`)
```
index.html              Whole animation (HTML + SVG + JS). seek(t) draws the frame at time t.
                        ?t=12.5 previews one frame. ?cover=1 shows the Reel cover.
assets/logo.png         Original logo, used unaltered (no recolour, stretch or crop)
assets/voiceover.mp3    Supplied narration, unedited
fonts/                  Hind Siliguri, Noto Sans Bengali, Baloo Da 2, Montserrat, Inter (OFL, woff2)
audio/sound_design.py   Original music score + SFX (numpy). Writes music.wav and sfx.wav
audio/mix.sh            VO clean-up, side-chain ducking, -14 LUFS master (ffmpeg)
audio/stems/            music.wav, sfx.wav, mix.wav (48 kHz)
scripts/render.js       Frame-accurate render through headless Chromium, piped to ffmpeg H.264
scripts/stills.js       Exports the cover and admission-screen PNGs
scripts/preview.js      Saves preview JPGs for chosen times
```

## Re-render
Requirements: Node 18+, Playwright (Chromium), ffmpeg, Python 3 with numpy.
```bash
cd source
python3 -m http.server 8766 --bind 127.0.0.1 &          # the logo mask needs http://
node scripts/render.js video_only.mp4                   # 1279 frames @ 30 fps
python3 audio/sound_design.py audio/stems               # music.wav + sfx.wav
audio/mix.sh assets/voiceover.mp3 audio/stems/music.wav audio/stems/sfx.wav audio/stems/mix.wav
ffmpeg -i video_only.mp4 -i audio/stems/mix.wav -map 0:v -map 1:a -c:v copy \
       -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart final.mp4
node scripts/stills.js ../deliverables                  # cover + admission still
```
To change text, edit the matching element in `index.html`; its id is noted next to the scene comment. Cue times are VO-time values wrapped in `c()`.
