import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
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

    while results["next"]:
        results = sp.next(results)
        tracks.extend(results["items"])

    return tracks


if __name__ == "__main__":
    playlist_url = input("paste your spotify playlist url: ")
    sp = get_spotify_client()
    pid = extract_playlist_id(playlist_url)
    tracks = get_playlist_tracks(sp, pid)
    print(f"got {len(tracks)} tracks")
    for item in tracks[:5]:
        t = item.get("track")
        if t:
            print(f"  {t['name']} - {t['artists'][0]['name']}")
