import gradio as gr
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
import json

# --- APP CONFIGURATION ---
APP_NAME = "AuraTune"
REDIRECT_URI = "http://localhost:8888/callback"
SCOPE = "user-library-read user-top-read playlist-modify-public playlist-modify-private"

# Comprehensive music database (Using standard hyphens for better compatibility)
music_data = {
    "Happy 😊": [
        "Happy - Pharrell Williams",
        "Uptown Funk - Bruno Mars",
        "Walking on Sunshine - Katrina & The Waves",
        "Can't Stop the Feeling! - Justin Timberlake",
        "Good Vibrations - The Beach Boys",
        "Vaathi Coming - Tamil (Master)"
    ],
    "Sad 😢": [
        "Someone Like You - Adele",
        "Let Her Go - Passenger",
        "Fix You - Coldplay",
        "Yesterday - The Beatles",
        "The Night We Met - Lord Huron",
        "Yamma Yamma - Tamil (7aum Arivu)"
    ],
    "Energetic ⚡": [
        "Believer - Imagine Dragons",
        "Eye of the Tiger - Survivor",
        "Thunder - Imagine Dragons",
        "Blinding Lights - The Weeknd",
        "Karuthavanlaam Galeejām - Tamil (Velaikkaran)",
        "Aaluma Doluma - Tamil (Vedalam)"
    ],
    "Chill 🌊": [
        "Sunflower - Post Malone",
        "Ocean Eyes - Billie Eilish",
        "Weightless - Marconi Union",
        "Nightcall - Kavinsky",
        "Peechankai - Tamil",
        "Vaseegara - Tamil (Minnale)"
    ],
    "Vibe 🔥": [
        "Arabic Kuthu - Tamil (Beast)",
        "Why This Kolaveri Di - Tamil (3)",
        "Starboy - The Weeknd",
        "Levitating - Dua Lipa",
        "Save Your Tears - The Weeknd",
        "Enjoy Enjaami - Tamil"
    ],
    "Melody 🎵": [
        "Munbe Vaa - Tamil (Sillunu Oru Kaadhal)",
        "Perfect - Ed Sheeran",
        "Thinking Out Loud - Ed Sheeran",
        "Enna Sona - Arijit Singh",
        "Tum Hi Ho - Arijit Singh",
        "Vizhiyil - Tamil (Deiva Thirumagal)"
    ]
}

def get_spotify_client(client_id, client_secret):
    if not client_id or not client_secret:
        return None
    try:
        # Using SpotifyOAuth for full user integration
        auth_manager = SpotifyOAuth(
            client_id=client_id.strip(),
            client_secret=client_secret.strip(),
            redirect_uri=REDIRECT_URI.strip(),
            scope=SCOPE,
            open_browser=True,
            cache_path=".spotify_cache"
        )
        # Force token check
        token_info = auth_manager.get_cached_token()
        if not token_info:
            # This will trigger the browser if run locally
            pass 
        return spotipy.Spotify(auth_manager=auth_manager)
    except Exception as e:
        print(f"Spotify Auth Error: {e}")
        return None

def search_spotify(sp, query):
    if not sp:
        return None
    try:
        results = sp.search(q=query, limit=1, type='track')
        if results and 'tracks' in results and results['tracks']['items']:
            track = results['tracks']['items'][0]
            return {
                "id": track['id'],
                "url": track['external_urls'].get('spotify', f"https://open.spotify.com/track/{track['id']}"),
                "preview": track.get('preview_url'),
                "album_art": track['album']['images'][0]['url'] if track['album']['images'] else "https://cdn-icons-png.flaticon.com/512/3844/3844724.png",
                "name": track['name'],
                "artist": track['artists'][0]['name'],
                "uri": track['uri']
            }
    except Exception as e:
        print(f"Search error for '{query}': {e}")
    return None

def recommend_music(mood, client_id, client_secret):
    songs = music_data.get(mood, [])
    sp = get_spotify_client(client_id, client_secret)
    
    html_output = "<div class='results-container'>"
    track_uris = []
    
    # If no Spotify client, show a note
    if not sp and client_id and client_secret:
        html_output += "<p style='color: #ffb86c; margin-bottom: 20px;'>⚠️ Spotify authentication failed. Using fallback search links.</p>"
    elif not sp:
        html_output += "<p style='color: #b3b3b3; margin-bottom: 20px;'>💡 Note: Add Spotify credentials to see real-time album art and sync your account!</p>"

    for song_query in songs:
        spotify_data = search_spotify(sp, song_query) if sp else None
        
        display_name = spotify_data.get('name') if spotify_data else (song_query.split(' - ')[0] if ' - ' in song_query else song_query)
        display_artist = spotify_data.get('artist') if spotify_data else (song_query.split(' - ')[1] if ' - ' in song_query else "")
        album_art = spotify_data.get('album_art') if spotify_data else "https://cdn-icons-png.flaticon.com/512/3844/3844724.png"
        spotify_url = spotify_data.get('url') if spotify_data else f"https://open.spotify.com/search/{song_query.replace(' ', '%20')}"
        
        if spotify_data:
            track_uris.append(spotify_data['uri'])
            
        html_output += f"""
        <div class='song-card'>
            <img src='{album_art}' class='album-art' alt='{display_name}'>
            <div class='song-info'>
                <div class='song-name'>{display_name}</div>
                <div class='artist-name'>{display_artist}</div>
            </div>
            <a href='{spotify_url}' target='_blank' class='play-btn'>
                <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M8 5v14l11-7z"/></svg> PLAY
            </a>
        </div>
        """
    
    if not songs:
        html_output += "<p style='text-align: center; color: #666;'>No songs found for this mood.</p>"
        
    html_output += "</div>"
    
    return html_output, track_uris

def create_playlist(mood, client_id, client_secret, track_uris):
    if not track_uris:
        return "⚠️ No tracks found! Please click 'REVEAL TUNES' with valid credentials first."
    
    sp = get_spotify_client(client_id, client_secret)
    if not sp:
        return "⚠️ Please provide valid Spotify Developer credentials to create a playlist automatically."
    
    try:
        user_info = sp.current_user()
        user_id = user_info['id']
        playlist_name = f"AuraTune: {mood}"
        playlist_desc = f"Your {mood} mood curated by AuraTune. ✨"
        
        playlist = sp.user_playlist_create(user_id, playlist_name, public=True, description=playlist_desc)
        sp.playlist_add_items(playlist['id'], track_uris)
        
        return f"✅ <b>Playlist Created!</b><br><a href='{playlist['external_urls']['spotify']}' target='_blank' style='color: #1DB954; font-weight: bold;'>Open Out of the Blue on Spotify →</a>"
    except Exception as e:
        return f"❌ <b>Error:</b> {str(e)}"

# --- CUSTOM CSS FOR PREMIUM LOOK ---
custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

:root {
    --spotify-green: #1DB954;
    --spotify-black: #121212;
    --glass-bg: rgba(255, 255, 255, 0.03);
    --glass-border: rgba(255, 255, 255, 0.1);
    --accent-gradient: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);
}

body {
    background-color: var(--spotify-black) !important;
    font-family: 'Outfit', sans-serif !important;
    color: white !important;
}

.gradio-container {
    background: radial-gradient(circle at 10% 10%, #1e3a24 0%, #121212 40%) !important;
    border: none !important;
    padding-top: 20px !important;
}

.header-container {
    text-align: center;
    padding: 60px 0 40px 0;
}

.header-container h1 {
    font-size: 5rem !important;
    font-weight: 800 !important;
    background: var(--accent-gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -3px;
    margin-bottom: 0 !important;
    filter: drop-shadow(0 0 30px rgba(29, 185, 84, 0.2));
}

.header-container p {
    color: #b3b3b3;
    font-size: 1.4rem;
    font-weight: 300;
    margin-top: -10px !important;
}

.glass-panel {
    background: var(--glass-bg) !important;
    backdrop-filter: blur(20px);
    border: 1px solid var(--glass-border) !important;
    border-radius: 32px !important;
    padding: 30px !important;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
}

.results-container {
    display: flex;
    flex-direction: column;
    gap: 16px;
    max-height: 600px;
    overflow-y: auto;
    padding-right: 15px;
    scrollbar-width: thin;
    scrollbar-color: var(--glass-border) transparent;
}

.results-container::-webkit-scrollbar {
    width: 6px;
}

.results-container::-webkit-scrollbar-thumb {
    background: var(--glass-border);
    border-radius: 10px;
}

.song-card {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid var(--glass-border);
    border-radius: 20px;
    padding: 16px 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.song-card:hover {
    background: rgba(255, 255, 255, 0.08);
    transform: scale(1.02) translateX(8px);
    border-color: var(--spotify-green);
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
}

.album-art {
    width: 72px;
    height: 72px;
    border-radius: 12px;
    object-fit: cover;
    box-shadow: 0 8px 16px rgba(0,0,0,0.5);
}

.song-info {
    flex-grow: 1;
}

.song-name {
    color: #fff;
    font-weight: 700;
    font-size: 1.2rem;
    margin-bottom: 4px;
}

.artist-name {
    color: var(--spotify-green);
    font-weight: 500;
    font-size: 0.95rem;
    opacity: 0.9;
}

.play-btn {
    background: var(--spotify-green);
    color: #000 !important;
    padding: 12px 24px;
    border-radius: 40px;
    text-decoration: none !important;
    font-weight: 800;
    font-size: 0.85rem;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(29, 185, 84, 0.3);
}

.play-btn:hover {
    transform: scale(1.1);
    background: #1ed760;
    box-shadow: 0 8px 25px rgba(29, 185, 84, 0.5);
}

.premium-btn {
    background: var(--accent-gradient) !important;
    color: black !important;
    font-weight: 800 !important;
    border-radius: 40px !important;
    border: none !important;
    padding: 18px !important;
    font-size: 1rem !important;
    letter-spacing: 1px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 10px 30px rgba(29, 185, 84, 0.2) !important;
}

.premium-btn:hover {
    transform: translateY(-4px) !important;
    box-shadow: 0 15px 40px rgba(29, 185, 84, 0.4) !important;
}

.secondary-btn {
    background: transparent !important;
    color: white !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: 40px !important;
    padding: 14px !important;
    transition: all 0.3s ease !important;
}

.secondary-btn:hover {
    background: var(--glass-border) !important;
    border-color: var(--spotify-green) !important;
}

.credential-info {
    font-size: 0.85rem;
    color: #888;
    line-height: 1.6;
}

.credential-info a {
    color: var(--spotify-green);
    text-decoration: none;
}

.status-msg {
    margin-top: 15px;
    padding: 20px;
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.05);
    border-left: 4px solid var(--spotify-green);
}
"""

with gr.Blocks(title=f"{APP_NAME} | Infinite Vibes") as app:
    track_uris_state = gr.State([])
    
    with gr.Column():
        gr.HTML(f"""
        <div class="header-container">
            <h1>{APP_NAME}</h1>
            <p>Intelligence in sound. Elegance in discovery.</p>
        </div>
        """)

        with gr.Row(equal_height=False):
            with gr.Column(scale=4):
                with gr.Group(elem_classes="glass-panel"):
                    gr.Markdown("### 🎚️ SELECT YOUR VIBE")
                    mood_input = gr.Dropdown(
                        choices=list(music_data.keys()),
                        label="",
                        value="Happy 😊",
                        container=False
                    )
                    
                    recommend_btn = gr.Button("REVEAL CURATED TUNES", elem_classes="premium-btn")
                    
                    with gr.Accordion("🔐 Spotify Integration (Optional)", open=False):
                        gr.HTML("""
                        <div class="credential-info">
                            1. Visit <a href="https://developer.spotify.com/dashboard" target="_blank">Spotify Dashboard</a><br>
                            2. Create an app and copy your IDs.<br>
                            3. Add <b>http://localhost:8888/callback</b> to Redirect URIs.<br><br>
                        </div>
                        """)
                        client_id = gr.Textbox(label="Client ID", placeholder="Paste your Client ID here...", type="password")
                        client_secret = gr.Textbox(label="Client Secret", placeholder="Paste your Client Secret here...", type="password")
                    
                    gr.Markdown("---")
                    playlist_btn = gr.Button("➕ CREATE SPOTIFY PLAYLIST", elem_classes="secondary-btn")
                    playlist_status = gr.HTML(elem_classes="status-msg")

            with gr.Column(scale=6):
                gr.Markdown("### ✨ PERSONALIZED SELECTION")
                output_area = gr.HTML(
                    value="<div style='color: #444; text-align: center; padding: 100px; font-size: 1.2rem;'>Select a mood to begin your journey...</div>",
                    elem_classes="glass-panel"
                )

        recommend_btn.click(
            fn=recommend_music,
            inputs=[mood_input, client_id, client_secret],
            outputs=[output_area, track_uris_state]
        )
        
        playlist_btn.click(
            fn=create_playlist,
            inputs=[mood_input, client_id, client_secret, track_uris_state],
            outputs=playlist_status
        )

        gr.HTML("""
        <footer style="text-align: center; margin-top: 80px; padding-bottom: 40px; opacity: 0.4;">
            <p style="color: #fff; font-size: 0.7rem; letter-spacing: 5px; font-weight: 600;">
                POWERED BY QUANTUM HARMONICS | DESIGNED BY ANTIGRAVITY
            </p>
        </footer>
        """)

if __name__ == "__main__":
    app.launch(
        css=custom_css,
        debug=True
    )
