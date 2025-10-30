import streamlit as st
import whisper
import os
from audio_recorder_streamlit import audio_recorder

# --- PAGE CONFIG (Must be the first Streamlit command) ---
st.set_page_config(
    page_title="Speech-to-ASL",
    page_icon="🤟", # You can use an emoji
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Add a footer to hide the default one
hide_streamlit_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            </style>
            """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)


# --- 1. The "Database" (Words) ---
ASL_DICT = {
    "hello": "videos/hello.mp4",
    "goodbye": "videos/goodbye.mp4",
    "thank you": "videos/thankyou.mp4",
    "thankyou": "videos/thankyou.mp4",
    "please": "videos/please.mp4",
    "help": "videos/help.mp4"
    # Add your other word videos here
}

# --- NEW: The "Database" (Alphabet) ---
# You MUST add all 26 letter videos to your 'videos/' folder
# and add their paths here.
ASL_ALPHABET_DICT = {
    'a': 'videos/A.mp4',
    'b': 'videos/B.mp4',
    'c': 'videos/c.mp4',
    'd': 'videos/d.mp4',
    'e': 'videos/e.mp4',
    'f': 'videos/f.mp4',
    'g': 'videos/g.mp4',
    'h': 'videos/h.mp4',
    'i': 'videos/i.mp4',
    'j': 'videos/j.mp4',
    'k': 'videos/k.mp4',
    'l': 'videos/l.mp4',
    'm': 'videos/m.mp4',
    'n': 'videos/n.mp4',
    'o': 'videos/o.mp4',
    'p': 'videos/p.mp4',
    'q': 'videos/q.mp4',
    'r': 'videos/r.mp4',
    's': 'videos/s.mp4',
    't': 'videos/t.mp4',
    'u': 'videos/u.mp4',
    'v': 'videos/v.mp4',
    'w': 'videos/w.mp4',
    'x': 'videos/x.mp4',
    'y': 'videos/y.mp4',
    'z': 'videos/z.mp4'
}


# --- 2. The Deep Learning Model ---
@st.cache_resource
def load_whisper_model():
    st.info("Loading Deep Learning model (Whisper)...")
    model = whisper.load_model("tiny")
    st.success("Deep Learning model loaded.")
    return model

model = load_whisper_model()

# --- 3. The Streamlit UI ---
st.title("Speech-to-ASL Translator (with Fingerspelling) 🤖🤟")
st.markdown("This app uses **OpenAI's Whisper** for speech recognition and a **dictionary lookup** for ASL signs.")
st.markdown("If a word is not in the dictionary, it will be **fingerspelled**.")

st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    st.header("1. Speak Here")
    
    audio_bytes = audio_recorder("Click to record", "Click to stop")

    if audio_bytes:
        st.audio(audio_bytes, format="audio/wav")
        
        with open("temp_audio.wav", "wb") as f:
            f.write(audio_bytes)
        
        st.info("Transcribing with Whisper...")
        try:
            result = model.transcribe("temp_audio.wav")
            transcribed_text = result["text"].lower().strip(" .,!?")
            
            st.subheader("You Said:")
            st.code(transcribed_text)
            
            st.session_state.text_to_sign = transcribed_text

        except Exception as e:
            st.error(f"Error during transcription: {e}")
            
        if os.path.exists("temp_audio.wav"):
            os.remove("temp_audio.wav")

with col2:
    st.header("2. See the Sign")

    if 'text_to_sign' in st.session_state and st.session_state.text_to_sign:
        
        text = st.session_state.text_to_sign
        words = text.split() # This will create ['please,', 'and', 'thank', 'you']
        
        st.info(f"Translating: {text}")

        sorted_keys = sorted(ASL_DICT.keys(), key=lambda x: len(x.split()), reverse=True)

        i = 0
        while i < len(words):
            found_match = False
            
            # 1. Check for phrase matches (e.g., "thank you")
            for key in sorted_keys:
                key_words = key.split()
                num_words_in_key = len(key_words)
                
                if i + num_words_in_key > len(words):
                    continue # This key is too long for the rest of the sentence

                # Get the current chunk of words from the sentence
                current_chunk = words[i : i + num_words_in_key]
                
                # --- NEW FIX: Clean each word in the chunk ---
                cleaned_chunk = [w.strip(".,!?") for w in current_chunk]
                
                # Check if the CLEANED chunk matches this key
                if cleaned_chunk == key_words:
                    # --- IT'S A MATCH! ---
                    video_path = ASL_DICT[key]
                    if os.path.exists(video_path):
                        st.subheader(f"Sign for: '{key}'")
                        st.video(video_path)
                    else:
                        st.error(f"Video file not found for '{key}'")
                    
                    i += num_words_in_key
                    found_match = True
                    break 
            
            # 2. If no phrase was found, it's a single word to fingerspell.
            if not found_match:
                # --- NEW FIX: Clean the word before spelling it ---
                word_to_spell = words[i].strip(".,!?")
                
                # NEW: Only spell if the cleaned word is not empty
                # (this handles the case where the "word" was just a comma)
                if word_to_spell: 
                    st.subheader(f"Spelling: '{word_to_spell}'")
                    
                    for letter in word_to_spell:
                        if letter in ASL_ALPHABET_DICT:
                            video_path = ASL_ALPHABET_DICT[letter]
                            if os.path.exists(video_path):
                                st.video(video_path)
                            else:
                                st.error(f"Alphabet video not found for '{letter}'")
                        else:
                            st.warning(f"No sign for character: '{letter}'")
                
                i += 1
                
    else:
        st.info("Record some audio to see the translation.")