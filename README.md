# Spotify Stats

analyzes your spotify playlists. shows audio features, top artists/genres, and vibes

## setup
1. go to developer.spotify.com and make an app
2. copy .env.example to .env and add your credentials
3. set redirect uri to http://localhost:8888/callback
4. `pip install -r requirements.txt`

## usage
```bash
# analyze a playlist (paste the spotify playlist url or uri)
python spotify_analyzer.py --playlist "https://open.spotify.com/playlist/..."

# compare two playlists
python spotify_analyzer.py --compare "playlist_url_1" "playlist_url_2"

# export report
python spotify_analyzer.py --playlist "url" --export report.txt
```

## what it shows
- average danceability, energy, valence, tempo
- top 10 artists in the playlist
- genre breakdown
- playlist "vibe" (hype/chill/sad/mixed)
- radar chart visualization

## example
```
Playlist: late night drives
Tracks: 47
Duration: 2h 34m

Vibe: chill

Audio Features (avg):
  Danceability: 0.62
  Energy: 0.41
  Valence: 0.35
  Tempo: 108.4

Top Artists:
  1. Frank Ocean (5 tracks)
  2. Daniel Caesar (4 tracks)
  3. SZA (3 tracks)
```

the radar chart is the coolest part imo. comparing a workout playlist vs a study playlist is wild

## requirements
- spotipy
- pandas
- matplotlib
- python-dotenv
