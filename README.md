# n4-demo

NEXIS-4 synthetic idol group — debut track **"Zero-Day Resonance"**.

Fully AI-generated (no human performers or human vocal recordings), produced with
AI singing pipelines (AudioLLM T2M / ACE-Step / DiffSinger paths), plus the
provided lyrics in `lyrics.txt`.

## Files

| File | Description |
|------|-------------|
| `lyrics.txt` | Song lyrics with section labels (Intro / Verses / Pre-Chorus / Chorus / Outro) |
| `music.wav` | Full track (WAV, 44.1 kHz) |
| `music.mp3` | Full track (MP3, 48 kHz, 64 kbps) |
| `LICENSE` | Business Source License 1.1 (converts to MIT after the Change Date) |

## How the track was made

The audio is machine-generated music: lyrics mapped to phonemes
(CMU), segmented into 28 segments (~74 s of vocals), synthesized with a neural
singing pipeline (DiffSinger csd_en + HiFi-GAN vocoder), then mixed with the
instrumental bed (128 BPM, F minor, hip-hop style with 808 sub-bass and dark
synths, like the "Drip" reference).

## License

This repository is licensed under the Business Source License 1.1.
It will automatically convert to the MIT License on the Change Date
(December 30, 2030).

See [LICENSE](LICENSE).
