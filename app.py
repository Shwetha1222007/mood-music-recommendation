import gradio as gr

music_data = {
    "Happy 😊": [
        "Happy – Pharrell Williams",
        "Uptown Funk – Bruno Mars",
        "Vaathi Coming – Tamil"
    ],
    "Sad 😢": [
        "Let Her Go – Passenger",
        "Someone Like You – Adele",
        "Yamma Yamma – Tamil"
    ],
    "Vibe 🔥": [
        "Arabic Kuthu – Tamil",
        "Why This Kolaveri Di – Tamil",
        "Blinding Lights – The Weeknd"
    ],
    "Melody 🎵": [
        "Munbe Vaa – Tamil",
        "Vaseegara – Tamil",
        "Perfect – Ed Sheeran"
    ]
}

def recommend_music(mood):
    return "\n".join(music_data.get(mood, []))

with gr.Blocks(theme=gr.themes.Soft()) as app:
    gr.Markdown("""
    # 🎧 Mood-Based Music Recommendation  
    ### Select your mood and get perfect song suggestions 🎶  
    ---
    """)

    mood = gr.Dropdown(
        choices=list(music_data.keys()),
        label="🎭 Choose Your Mood",
        value="Happy 😊"
    )

    output = gr.Textbox(
        label="🎶 Recommended Songs",
        lines=6,
        interactive=False
    )

    btn = gr.Button("🎵 Recommend Music")

    btn.click(fn=recommend_music, inputs=mood, outputs=output)

    gr.Markdown("💡 *A simple Python + Gradio mini project*")

app.launch()
