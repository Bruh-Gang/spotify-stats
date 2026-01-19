import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
import os
import time
from dotenv import load_dotenv

load_dotenv()

# spotify api is actually pretty cool
CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8888/callback")

SCOPE = "user-library-read playlist-read-private playlist-read-collaborative"


def get_spotify_client():
    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE,
        cache_path=".spotify_cache"
    ))
    return sp


def extract_playlist_id(playlist_input):
    # handles full url or just the id
    if "open.spotify.com/playlist/" in playlist_input:
        pid = playlist_input.split("playlist/")[1]
        if "?" in pid:
            pid = pid.split("?")[0]
        return pid
    elif playlist_input.startswith("spotify:playlist:"):
        return playlist_input.split("spotify:playlist:")[1]
    else:
        return playlist_input


def get_playlist_tracks(sp, playlist_id):
    tracks = []
    results = None

    try:
        results = sp.playlist_tracks(playlist_id)
    except Exception as e:
        print("that playlist is private or doesnt exist")
        return []

    tracks.extend(results["items"])

    # spotify gives you 100 tracks at a time max
    while results["next"]:
        time.sleep(0.1)
        results = sp.next(results)
        tracks.extend(results["items"])

    return tracks


def build_track_dataframe(sp, tracks):
    track_data = []
    track_ids = []

    for item in tracks:
        track = item.get("track")
        if track is None or track.get("id") is None:
            continue

        track_ids.append(track["id"])
        artists = [a["name"] for a in track["artists"]]
        duration_ms = track.get("duration_ms", 0)

        track_data.append({
            "id": track["id"],
            "name": track["name"],
            "artist": artists[0],
            "all_artists": artists,
            "album": track["album"]["name"],
            "popularity": track.get("popularity", 0),
            "duration_ms": duration_ms,
        })

    df = pd.DataFrame(track_data)

    # spotify api only lets you do 50 at a time which is annoying
    all_features = []
    for i in range(0, len(track_ids), 50):
        batch = track_ids[i:i + 50]
        time.sleep(0.1)
        features = sp.audio_features(batch)
        all_features.extend(features)

    feature_rows = []
    for f in all_features:
        if f is None:
            feature_rows.append({})
            continue
        feature_rows.append({
            "id": f["id"],
            "danceability": f["danceability"],
            "energy": f["energy"],
            "valence": f["valence"],
            "tempo": f["tempo"],
            "acousticness": f["acousticness"],
            "instrumentalness": f["instrumentalness"],
            "loudness": f["loudness"],
            "speechiness": f["speechiness"],
            "liveness": f["liveness"],
        })

    features_df = pd.DataFrame(feature_rows)
    df = df.merge(features_df, on="id", how="left")

    return df


if __name__ == "__main__":
    playlist_url = input("paste your spotify playlist url: ")
    sp = get_spotify_client()
    pid = extract_playlist_id(playlist_url)
    tracks = get_playlist_tracks(sp, pid)
    print(f"got {len(tracks)} tracks, fetching audio features...")
    df = build_track_dataframe(sp, tracks)
    print(df[["name", "artist", "danceability", "energy", "valence", "tempo"]].head(10))
    print(f"\ntotal tracks with features: {len(df.dropna())}")
