import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
import os
import time
import argparse
import sys
from collections import Counter
from dotenv import load_dotenv
import charts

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
        sys.exit(1)

    tracks.extend(results["items"])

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
        artist_ids = [a["id"] for a in track["artists"]]
        duration_ms = track.get("duration_ms", 0)

        track_data.append({
            "id": track["id"],
            "name": track["name"],
            "artist": artists[0],
            "all_artists": artists,
            "artist_ids": artist_ids,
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


def get_artist_genres(sp, artist_ids_list):
    all_ids = []
    for ids in artist_ids_list:
        all_ids.extend(ids)
    unique_ids = list(set(all_ids))

    genres_by_artist = {}

    # again with the 50 limit lol
    for i in range(0, len(unique_ids), 50):
        batch = unique_ids[i:i + 50]
        time.sleep(0.1)
        result = sp.artists(batch)
        for artist in result["artists"]:
            if artist:
                genres_by_artist[artist["id"]] = artist.get("genres", [])

    return genres_by_artist


def get_vibe(avg_energy, avg_valence):
    # my own vibe algorithm lol
    if avg_energy > 0.7 and avg_valence > 0.5:
        return "hype"
    elif avg_energy < 0.45 and avg_valence < 0.4:
        return "chill"
    elif avg_energy < 0.5 and avg_valence < 0.35:
        return "sad"
    else:
        return "mixed"


def format_duration(total_ms):
    total_seconds = total_ms // 1000
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    if hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    return f"{minutes}m {seconds}s"


def analyze_playlist(sp, playlist_url):
    playlist_id = extract_playlist_id(playlist_url)

    print(f"\nfetching playlist info...")
    try:
        playlist_info = sp.playlist(playlist_id, fields="name,id,tracks.total")
    except Exception:
        print("that playlist is private or doesnt exist")
        sys.exit(1)

    playlist_name = playlist_info["name"]
    print(f"got it! analyzing '{playlist_name}'...\n")

    raw_tracks = get_playlist_tracks(sp, playlist_id)
    print(f"fetching audio features for {len(raw_tracks)} tracks...")
    df = build_track_dataframe(sp, raw_tracks)

    print("getting artist genres...")
    genres_by_artist = get_artist_genres(sp, df["artist_ids"].tolist())

    all_genres = []
    for ids in df["artist_ids"]:
        for aid in ids:
            all_genres.extend(genres_by_artist.get(aid, []))

    genre_counts = Counter(all_genres)
    artist_counts = Counter(df["artist"].tolist())

    avg_energy = df["energy"].mean()
    avg_valence = df["valence"].mean()
    avg_dance = df["danceability"].mean()
    avg_acousticness = df["acousticness"].mean()
    avg_instrumentalness = df["instrumentalness"].mean()
    avg_tempo = df["tempo"].mean()
    avg_loudness = df["loudness"].mean()
    total_duration = df["duration_ms"].sum()

    vibe = get_vibe(avg_energy, avg_valence)

    # this is so satisfying to look at
    print("=====================================")
    print("SPOTIFY STATS - Playlist Analysis")
    print("=====================================")
    print(f"\nPlaylist: {playlist_name}")
    print(f"Tracks: {len(df)}")
    print(f"Duration: {format_duration(total_duration)}")
    print(f"\nVibe: {vibe}")
    print("\n-------------------------------------")
    print("Audio Features (averages):")
    print("-------------------------------------")
    print(f"  Danceability:      {avg_dance:.2f}")
    print(f"  Energy:            {avg_energy:.2f}")
    print(f"  Valence:           {avg_valence:.2f}")
    print(f"  Acousticness:      {avg_acousticness:.2f}")
    print(f"  Instrumentalness:  {avg_instrumentalness:.2f}")
    print(f"  Tempo:             {avg_tempo:.1f} BPM")
    print(f"  Loudness:          {avg_loudness:.1f} dB")
    print("\n-------------------------------------")
    print("Top 10 Artists:")
    print("-------------------------------------")
    for i, (artist, count) in enumerate(artist_counts.most_common(10), 1):
        track_word = "track" if count == 1 else "tracks"
        print(f"  {i}. {artist.ljust(22)} ({count} {track_word})")
    print("\n-------------------------------------")
    print("Top Genres:")
    print("-------------------------------------")
    for i, (genre, count) in enumerate(genre_counts.most_common(8), 1):
        print(f"  {i}. {genre.ljust(22)} ({count} occurrences)")

    feature_avgs = {
        "danceability": avg_dance,
        "energy": avg_energy,
        "valence": avg_valence,
        "acousticness": avg_acousticness,
        "instrumentalness": avg_instrumentalness,
    }
    charts.make_radar_chart(feature_avgs, playlist_name)
    charts.make_bar_chart(df, playlist_name)

    return df, feature_avgs, playlist_name


def compare_playlists(sp, url1, url2):
    print("analyzing playlist 1...")
    df1, avgs1, name1 = analyze_playlist(sp, url1)
    print("\n\nanalyzing playlist 2...")
    df2, avgs2, name2 = analyze_playlist(sp, url2)

    # side by side comparison - the formatting here is a bit janky but it works
    print("\n\n========================================")
    print("COMPARISON")
    print("========================================")
    print(f"{'Feature'.ljust(20)} {'  ' + name1[:20].ljust(22)} {'  ' + name2[:20]}")
    print("-" * 68)

    features = ["danceability", "energy", "valence", "acousticness", "instrumentalness"]
    for feat in features:
        v1 = avgs1.get(feat, 0)
        v2 = avgs2.get(feat, 0)
        label = feat.ljust(20)
        print(f"{label} {str(round(v1, 3)).ljust(24)} {str(round(v2, 3))}")

    print("-" * 68)
    vibe1 = get_vibe(avgs1["energy"], avgs1["valence"])
    vibe2 = get_vibe(avgs2["energy"], avgs2["valence"])
    print(f"{'Vibe'.ljust(20)} {vibe1.ljust(24)} {vibe2}")

    charts.make_comparison_chart(avgs1, avgs2, name1, name2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="spotify playlist analyzer")
    parser.add_argument("--playlist", type=str, help="spotify playlist url or uri")
    parser.add_argument("--compare", nargs=2, metavar=("URL1", "URL2"), help="compare two playlists")
    args = parser.parse_args()

    sp = get_spotify_client()

    if args.compare:
        compare_playlists(sp, args.compare[0], args.compare[1])
    elif args.playlist:
        analyze_playlist(sp, args.playlist)
    else:
        parser.print_help()
