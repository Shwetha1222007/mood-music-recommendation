import gradio as gr
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import os

# --- APP CONFIGURATION ---
APP_NAME = "AuraTune"  # Replaced "Harmony Mood" with "AuraTune"
REDIRECT_URI = "http://localhost:8888/callback"

# Comprehensive music database (Used as seeds for Spotify search or fallback)
music_data = {
    "Happy 😊": [
        "Happy – Pharrell Williams",
        "Uptown Funk – Bruno Mars",
        "Walking on Sunshine – Katrina & The Waves",
        "Can't Stop the Feeling! – Justin Timberlake",
        "Good Vibrations – The Beach Boys",
        "Vaathi Coming – Tamil (Master)"
    ],
    "Sad 😢": [
        "Someone Like You – Adele",
        "Let Her Go – Passenger",
        "Fix You – Coldplay",
        "Yesterday – The Beatles",
        "The Night We Met – Lord Huron",
        "Yamma Yamma – Tamil (7aum Arivu)"
    ],
    "Energetic ⚡": [
        "Believer – Imagine Dragons",
        "Eye of the Tiger – Survivor",
        "Thunder – Imagine Dragons",
        "Blinding Lights – The Weeknd",
        "Karuthavanlaam Galeejām – Tamil (Velaikkaran)",
        "Aaluma Doluma – Tamil (Vedalam)"
    ],
    "Chill 🌊": [
        "Sunflower – Post Malone",
        "Ocean Eyes – Billie Eilish",
        "Weightless – Marconi Union",
        "Nightcall – Kavinsky",
        "Peechankai – Tamil",
        "Vaseegara – Tamil (Minnale)"
    ],
    "Vibe 🔥": [
        "Arabic Kuthu – Tamil (Beast)",
        "Why This Kolaveri Di – Tamil (3)",
        "Starboy – The Weeknd",
        "Levitating – Dua Lipa",
        "Save Your Tears – The Weeknd",
        "Enjoy Enjaami – Tamil"
    ],
    "Melody 🎵": [
        "Munbe Vaa – Tamil (Sillunu Oru Kaadhal)",
        "Perfect – Ed Sheeran",
        "Thinking Out Loud – Ed Sheeran",
        "Enna Sona – Arijit Singh",
        "Tum Hi Ho – Arijit Singh",
        "Vizhiyil – Tamil (Deiva Thirumagal)"
    ]
}

def get_spotify_client(client_id, client_secret):
    if not client_id or not client_secret:
        return None
    try:
        auth_manager = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
        return spotipy.Spotify(auth_manager=auth_manager)
    except Exception as e:
        print(f"Spotify Auth Error: {e}")
        return None

def search_spotify(sp, query):
    if not sp:
        return None
    try:
        results = sp.search(q=query, limit=1, type='track')
        if results['tracks']['items']:
            track = results['tracks']['items'][0]
            return {
                "url": track['external_urls']['spotify'],
                "preview": track['preview_url'],
                "album_art": track['album']['images'][0]['url'] if track['album']['images'] else None,
                "name": track['name'],
                "artist": track['artists'][0]['name']
            }
    except Exception as e:
        print(f"Search error: {e}")
    return None

def recommend_music(mood, client_id, client_secret):
    songs = music_data.get(mood, [])
    sp = get_spotify_client(client_id, client_secret)
    
    html_output = "<div style='display: grid; grid-template-columns: 1fr; gap: 20px; max-height: 500px; overflow-y: auto; padding: 15px; scrollbar-width: thin;'>"
    
    for song_query in songs:
        spotify_data = search_spotify(sp, song_query) if sp else None
        
        display_name = spotify_data['name'] if spotify_data else song_query.split(' – ')[0]
        display_artist = spotify_data['artist'] if spotify_data else (song_query.split(' – ')[1] if ' – ' in song_query else "")
        album_art = spotify_data['album_art'] if spotify_data else "https://cdn-icons-png.flaticon.com/512/3844/3844724.png"
        spotify_url = spotify_data['url'] if spotify_data else f"https://open.spotify.com/search/{song_query.replace(' ', '%20')}"
        
        html_output += f"""
        <div style='
            background: rgba(255, 255, 255, 0.05);
            padding: 15px;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            display: flex;
            align-items: center;
            gap: 20px;
            transition: all 0.3s ease;
        ' onmouseover="this.style.background='rgba(255, 255, 255, 0.1)'; this.style.transform='scale(1.02)';" onmouseout="this.style.background='rgba(255, 255, 255, 0.05)'; this.style.transform='scale(1)';" >
            <img src='{album_art}' style='width: 60px; height: 60px; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.5);'>
            <div style='flex-grow: 1;'>
                <div style='color: #fff; font-weight: 700; font-size: 1.1rem;'>{display_name}</div>
                <div style='color: #1DB954; font-size: 0.9rem; font-weight: 500;'>{display_artist}</div>
            </div>
            <a href='{spotify_url}' target='_blank' style='
                background: #1DB954;
                color: #000;
                padding: 10px 18px;
                border-radius: 25px;
                text-decoration: none;
                font-weight: 800;
                font-size: 0.85rem;
                display: flex;
                align-items: center;
                gap: 8px;
                transition: transform 0.2s;
            ' onmouseover="this.style.transform='scale(1.1)'" onmouseout="this.style.transform='scale(1)'">
                <img src='https://cdn-icons-png.flaticon.com/512/174/174872.png' style='width: 16px;'> PLAY
            </a>
        </div>
        """
    
    html_output += "</div>"
    return html_output

# --- STYLING ---
custom_css = """
body {
    background: #121212 !important;
    font-family: 'Circular Std', 'Inter', sans-serif;
}
.gradio-container {
    background: linear-gradient(180deg, #1e1e1e 0%, #121212 100%) !important;
    border: none !important;
    max-width: 1200px !important;
}
.main-content {
    padding: 40px !important;
}
h1 {
    font-size: 3.5rem !important;
    background: linear-gradient(90deg, #1DB954 0%, #1ed760 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 900 !important;
    text-align: center;
    margin-bottom: 10px !important;
}
.subtitle {
    text-align: center;
    color: #b3b3b3;
    font-size: 1.2rem;
    margin-bottom: 40px;
}
.spotify-setup {
    background: rgba(29, 185, 84, 0.05) !important;
    border-radius: 15px !important;
    border: 1px solid rgba(29, 185, 84, 0.2) !important;
    padding: 20px !important;
}
.recommend-btn {
    background: #1DB954 !important;
    color: black !important;
    font-weight: 800 !important;
    border-radius: 30px !important;
    font-size: 1.1rem !important;
    padding: 15px !important;
    width: 100% !important;
    border: none !important;
    margin-top: 20px !important;
    transition: all 0.3s ease !important;
}
.recommend-btn:hover {
    background: #1ed760 !important;
    transform: scale(1.03) !important;
    box-shadow: 0 10px 20px rgba(29, 185, 84, 0.3) !important;
}
label {
    color: #fff !important;
    font-weight: 600 !important;
}
input, .dropdown {
    background: #282828 !important;
    border: 1px solid transparent !important;
    border-radius: 8px !important;
    color: white !important;
}
input:focus {
    border-color: #1DB954 !important;
}
"""

with gr.Blocks(title=f"{APP_NAME} | Spotify Powered") as app:
    with gr.Column(elem_classes="main-content"):
        gr.HTML(f"""
        <div style="margin-bottom: 30px;">
            <h1>{APP_NAME}</h1>
            <p class="subtitle">Personalized mood exploration powered by Spotify Ecosystem</p>
        </div>
        """)

        with gr.Row():
            # Left Column: Configuration & Inputs
            with gr.Column(scale=4):
                with gr.Accordion("⚙️ Spotify API Integration", open=False):
                    gr.Markdown("Get your credentials from [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)")
                    client_id = gr.Textbox(label="Client ID", placeholder="Enter your Spotify Client ID...", type="password")
                    client_secret = gr.Textbox(label="Client Secret", placeholder="Enter your Spotify Client Secret...", type="password")
                
                with gr.Column(elem_classes="spotify-setup"):
                    mood_input = gr.Dropdown(
                        choices=list(music_data.keys()),
                        label="🎭 What's your vibe right now?",
                        value="Happy 😊"
                    )
                    recommend_btn = gr.Button("🔥 CURATE PLAYLIST", elem_classes="recommend-btn")
                
                gr.HTML("""
                <div style="margin-top: 25px; padding: 15px; background: #282828; border-radius: 10px; opacity: 0.8;">
                    <p style="color: #b3b3b3; font-size: 0.9rem; margin: 0;">
                        <b>Pro Tip:</b> Entering your Spotify credentials enables <i>Real-Time Search</i>, showing album art and direct play buttons!
                    </p>
                </div>
                """)

            # Right Column: Results
            with gr.Column(scale=6):
                gr.HTML("<h3 style='color: #fff; margin-bottom: 20px;'>🎧 Your Dynamic Selection</h3>")
                output_area = gr.HTML(
                    value=recommend_music("Happy 😊", "", "") # Initial empty call
                )

        recommend_btn.click(
            fn=recommend_music,
            inputs=[mood_input, client_id, client_secret],
            outputs=output_area
        )

        gr.HTML("""
        <div style="text-align: center; margin-top: 50px; opacity: 0.4;">
            <p style="color: #fff; font-size: 0.8rem; letter-spacing: 2px;">
                CONNECTED TO SPOTIFY CORE | DESIGNED BY ANTIGRAVITY
            </p>
        </div>
        """)

app.launch(
    theme=gr.themes.Soft(),
    css=custom_css
)