# Input on the beat

**Problem:** Players hit in time and are judged wrong, or the game drifts from the music.

**Use when:** Input is judged against music: rhythm games, or a timed action on the beat in any genre.

**How:**

1. Take song time from audio playback, corrected for output delay, not from counted frames.
2. Judge each input by when it happened, not by the frame that handled it.
3. Let players set the sound-picture offset. A tap test includes input delay.
4. Keep hit windows as data in milliseconds. One named example: osu! allows 80 − 6 × its difficulty value either side for the best grade.
5. Log the signed error of each hit.

**Check in play:** Fail if the median error stays early or late after setup, grows over a long song, or the same recorded input times are judged differently at another frame rate. Try wireless audio too.

**Fails when:** Music is only mood, or a turn waits for the player.

**Source:** [Godot, Sync the gameplay with audio](https://docs.godotengine.org/en/stable/tutorials/audio/sync_with_audio.html) (output delay, drift); [Rhythm Quest devlog 10](https://rhythmquestgame.com/devlog/10.html) (audio, picture and input delay); [osu! difficulty](https://osu.ppy.sh/wiki/en/Beatmap/Overall_difficulty), read 2026-12-23. Steps 2, 5 and checks: own, untested.
