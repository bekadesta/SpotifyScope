# SpotifyScope

Run `uv sync --frozen` and then `uv run main.py`. Once the test R² appears,
open http://127.0.0.1:8765. Press Ctrl+C to stop.

The local server fits the gradient boosting pipeline from
`notebooks/Modeling.ipynb` at startup using the checked-in feature CSV and
the same grouped split (seed 42). No Spotify account or API key is needed.
Reloading clears the song details and resets all nine audio values to 0.50.
Enter the song details, adjust the sliders or type exact values, then select
Estimate popularity to score the song.

Use minutes:seconds for duration and 0–1 for audio features except tempo
(BPM) and loudness (dB). The title and album supply the 17 text features.
Scores are rounded predictions, not live Spotify statistics.

Background photo by [Shreyas Jadhav on Unsplash](https://unsplash.com/photos/a-crowd-of-people-in-front-of-a-stage-with-lights-GhTpZ8D6huk).
