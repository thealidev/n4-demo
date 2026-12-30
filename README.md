# n4-demo

NEXIS-4 synthetic idol group — debut track **"Zero-Day Resonance"**.

Fully AI-generated (no human performers or human vocal recordings), produced with
ACE-Step text-to-music on Replicate (`fishaudio/ace-step-1.5`), plus the
provided lyrics in `lyrics.txt`.

## Files

| File | Description |
|------|-------------|
| `lyrics.txt` | Song lyrics with section labels (Intro / Verses / Pre-Chorus / Chorus / Outro) |
| `music.wav` | Full track (WAV, 44.1 kHz) |
| `music.mp3` | Full track (MP3, 48 kHz, 64 kbps) |
| `LICENSE` | Business Source License 1.1 (converts to MIT after the Change Date) |

## How the track was made

The audio is machine-generated music: lyrics + style prompt fed to ACE-Step
(`fishaudio/ace-step-1.5` on Replicate GPU) — 128 BPM, F minor, powerful hip-hop
style (dark synths, 808 sub-bass, melodic K-pop chorus, like the "Drip" reference).
Output: MP3 (48 kHz, 64 kbps) converted to WAV (44.1 kHz stereo).

## License

This repository is licensed under the Business Source License 1.1.
It will automatically convert to the MIT License on the Change Date
(December 30, 2030).

See [LICENSE](LICENSE).
