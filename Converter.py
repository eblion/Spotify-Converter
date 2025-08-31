import os
import spotipy
import spotipy.oauth2 as oauth2
import yt_dlp
from youtube_search import YoutubeSearch
import multiprocessing
import urllib.request
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, APIC, error
import re

# Your Spotify credentials (Input in the quotation marks)
client_id = "INPUTHERE"
client_secret = "INPUTHERE"
username = "INPUTHERE"

def write_tracks(text_file: str, tracks: dict):
    with open(text_file, 'w+', encoding='utf-8') as file_out:
        while True:
            for item in tracks['items']:
                track = item['track'] if 'track' in item else item
                try:
                    track_url = track['external_urls']['spotify']
                    track_name = track['name']
                    track_artist = track['artists'][0]['name']
                    album_art_url = track['album']['images'][0]['url']
                    csv_line = f"{track_name},{track_artist},{track_url},{album_art_url}\n"
                    try:
                        file_out.write(csv_line)
                    except UnicodeEncodeError:
                        print("Encoding error on:", track_name)
                except KeyError:
                    print(u'Skipping track {0} by {1}'.format(track['name'], track['artists'][0]['name']))
            if tracks['next']:
                tracks = spotify.next(tracks)
            else:
                break

def write_playlist(username, playlist_id):
    results = spotify.playlist(playlist_id, fields='tracks,next,name')
    playlist_name = results['name']
    albumArtUrls = []
    for item in results['tracks']['items']:
        track = item['track']
        if track and track['album'] and track['album']['images']:
            albumArtUrls.append(track['album']['images'][0]['url'])
    reference_file = f"{playlist_name}.txt"
    write_tracks(reference_file, results['tracks'])
    return playlist_name, albumArtUrls

def find_and_download_songs(reference_file: str):
    TOTAL_ATTEMPTS = 10
    with open(reference_file, "r", encoding='utf-8') as file:
        for line in file:
            temp = line.split(",")
            name, artist, album_art_url = temp[0], temp[1], temp[3]
            text_to_search = f"{artist} - {name} official audio"
            best_url = None
            attempts_left = TOTAL_ATTEMPTS
            while attempts_left > 0:
                try:
                    results_list = YoutubeSearch(text_to_search, max_results=1).to_dict()
                    best_url = "https://www.youtube.com{}".format(results_list[0]['url_suffix'])
                    break
                except IndexError:
                    attempts_left -= 1
                    print(f"No valid URLs found for {text_to_search}, retrying...")
            if best_url is None:
                print(f"No valid URLs for {text_to_search}, skipping.")
                continue
            with open(f'{name}.jpg', 'wb') as f:
                f.write(urllib.request.urlopen(album_art_url).read())
            print("Downloading:", text_to_search)
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl':'%(title)s',
                'embedthumbnail': True,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }, {
                    'key': 'FFmpegMetadata',
                }]
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(best_url, download=True)
                filename = ydl.prepare_filename(info_dict)
            audio = MP3(f'{filename}.mp3', ID3=ID3)
            try:
                audio.add_tags()
            except error:
                pass
            audio.tags.add(
                APIC(
                    encoding=3,
                    mime="image/jpeg",
                    type=3,
                    desc='Cover',
                    data=open(f"{name}.jpg", mode='rb').read()
                )
            )
            audio.save()
            os.remove(f"{name}.jpg")

def multicore_find_and_download_songs(reference_file: str, cpu_count: int):
    with open(reference_file, "r", encoding='utf-8') as file:
        lines = file.readlines()
    number_of_songs = len(lines)
    songs_per_cpu = number_of_songs // cpu_count
    extra_songs = number_of_songs - (cpu_count * songs_per_cpu)
    cpu_count_list = []
    for cpu in range(cpu_count):
        songs = songs_per_cpu + (1 if cpu < extra_songs else 0)
        cpu_count_list.append(songs)
    index = 0
    file_segments = []
    for cpu in cpu_count_list:
        right = cpu + index
        segment = lines[index:right]
        index += cpu
        file_segments.append(segment)
    processes = []
    for segment_index, segment in enumerate(file_segments):
        p = multiprocessing.Process(target=multicore_handler, args=(segment, segment_index))
        processes.append(p)
    for p in processes:
        p.start()
    for p in processes:
        p.join()

def multicore_handler(reference_list: list, segment_index: int):
    reference_filename = f"{segment_index}.txt"
    with open(reference_filename, 'w+', encoding='utf-8') as file_out:
        for line in reference_list:
            file_out.write(line)
    find_and_download_songs(reference_filename)
    if os.path.exists(reference_filename):
        os.remove(reference_filename)

def enable_multicore(autoenable=False, maxcores=None, buffercores=1):
    native_cpu_count = multiprocessing.cpu_count() - buffercores
    if autoenable:
        if maxcores:
            return min(maxcores, native_cpu_count)
        return native_cpu_count
    multicore_query = input("Enable multiprocessing (Y or N): ")
    if multicore_query.lower() not in ["y","yes"]:
        return 1
    core_count_query = int(input("Max core count (0 for all cores): "))
    return native_cpu_count if core_count_query == 0 else min(core_count_query, native_cpu_count)

if __name__ == "__main__":
    playlist_uri = input("Playlist URI/Link: ")
    if "https://open.spotify.com/playlist/" in playlist_uri:
        playlist_uri = playlist_uri.split("playlist/")[1].split("?")[0]

    multicore_support = enable_multicore(autoenable=False, maxcores=None, buffercores=1)
    auth_manager = oauth2.SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
    spotify = spotipy.Spotify(auth_manager=auth_manager)

    playlist_name, albumArtUrls = write_playlist(username, playlist_uri)
    reference_file = f"{playlist_name}.txt"

if not os.path.exists(playlist_name):
    os.makedirs(playlist_name)

# Use the full path to the reference file
reference_file_path = os.path.join(playlist_name, reference_file)
os.rename(reference_file, reference_file_path) if not os.path.exists(reference_file_path) else None

if multicore_support > 1:
    multicore_find_and_download_songs(reference_file_path, multicore_support)
else:
    find_and_download_songs(reference_file_path)


    if os.path.exists(reference_file):
        os.remove(reference_file)

    print("Operation complete.")
