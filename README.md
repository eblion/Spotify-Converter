# Spotify Playlist to MP3 Converter  

This is a Python script that downloads songs from a Spotify playlist as MP3s by searching YouTube, extracting audio, and embedding album art into a folder for personal use.  

---

## Features
- Download all tracks from a Spotify playlist  
- Fetches audio from YouTube using [`yt-dlp`] 
- Automatically embeds Spotify album art into MP3s  
- Creates a folder named after the playlist and organizes files inside  

---

## Requirements

### 1. Must have Python (Version >= 3.8)  

---

### 2. Must have pip dependencies  
To install:
Open a terminal and run:  

```
pip install spotipy yt-dlp youtube-search-python mutagen
```
---

### 3. Must have FFmpeg
- FFmpeg is required for audio conversion and embedding album art into folders.
- Download FFmpeg from: 👉 https://ffmpeg.org/download.html
- Extract the download into a newly created folder named FFmpeg
- Finally, add it to your PATH by editing your system's environment variables

Test download using this:
``` 
 ffmpeg -version
```

--- 

### 4. Must have a Spotify Developer App
- Make an App using the Spotify Developer Site
- Once done, copy the Client ID and Client Secret into the code

--- 

### 5. Must have your Spotify Playlist URI for your playlist
- Open Spotify → Right click playlist → Share → Embed Playlist → Click Show Code →
Copy the URL in the code
- Ex: https://open.spotify.com/playlist/5A0aBcsLLnzMOdc2ImhksX?si=xxxx
- You can paste either the full link or just the ID (5A0aBcsLLnzMOdc2ImhksX).

---

### Usage
- Run the script in the terminal:
```
python converter.py
```

- Paste your playlist URI/Link when prompted
- Choose whether to enable multiprocessing (Y/N)
- Enter how many CPU cores to use (0 = all available)
- Wait for downloads to finish
- All songs will be saved into a folder named after your playlist.


Have Fun! Use Responsibly!

**Disclaimer:** This project was made for educational purposes only, and I am not liable for any misuse of this code, including violations of Spotify’s Terms of Service or privacy policy.  
