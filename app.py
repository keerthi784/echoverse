import streamlit as st
import os
import tempfile
import base64
from io import BytesIO
from dotenv import load_dotenv
# from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
# import torch
from ibm_watson import TextToSpeechV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
import requests
import json
from gtts import gTTS
# Temporarily comment out Granite imports to fix blank screen
# from ibm_watsonx_ai.foundation_models import Model
# from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
# from ibm_watsonx_ai import Credentials
# from streamlit_option_menu import option_menu  # Not currently used
import time

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="EchoVerse - AI Audiobook Creator",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful UI
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    
    .subtitle {
        text-align: center;
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 3rem;
    }
    
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .text-comparison {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    
    .audio-player {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem;
        margin: 2rem 0;
        text-align: center;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
</style>
""", unsafe_allow_html=True)

class EchoVerse:
    def __init__(self):
        self.setup_watson_tts()
        self.setup_granite_model()
        
    def setup_watson_tts(self):
        """Initialize IBM Watson Text-to-Speech"""
        try:
            api_key = os.getenv('IBM_WATSON_API_KEY')
            url = os.getenv('IBM_WATSON_URL')
            
            # 
            # This reads the token from your .env file
            self.hf_token = os.getenv('HUGGINGFACE_API_TOKEN')  
            
            if api_key and api_key != 'your_watson_api_key_here':
                authenticator = IAMAuthenticator(api_key)
                self.tts = TextToSpeechV1(authenticator=authenticator)
                self.tts.set_service_url(url)
                self.watson_available = True
            else:
                self.watson_available = False
                st.info(" Watson TTS not configured. Using Google TTS as free alternative. For better quality voices, add IBM Watson credentials to .env file")
        except Exception as e:
            self.watson_available = False
            st.error(f"Watson TTS setup failed: {str(e)}")
    
    def setup_granite_model(self):
        """Initialize text processing (Granite temporarily disabled)"""
        try:
            # Temporarily disable Granite to fix blank screen issue
            self.model_available = True
            st.success(" AI text processing ready! (Rule-based mode)")
        except Exception as e:
            self.model_available = False
            st.error(f"Text processing setup failed: {str(e)}")
    
    def rewrite_text_with_tone(self, text, tone):
        """Rewrite text with specified tone using Hugging Face API or rule-based approach"""
        if not self.model_available:
            return text
        
        try:
            # 
            # Try Hugging Face API first if token is available
            if hasattr(self, 'hf_token') and self.hf_token and self.hf_token != 'your_huggingface_token_here':  
                hf_result = self._huggingface_rewrite(text, tone)
                if hf_result:
                    return hf_result
            
            # Fallback to rule-based rewriting
            return self._rule_based_rewrite(text, tone)
                
        except Exception as e:
            st.error(f"Text rewriting failed: {str(e)}")
            return text
    
    def _huggingface_rewrite(self, text, tone):
        """Use Hugging Face API for text rewriting"""
        try:
            # 👉 USE YOUR API KEY IN THE REQUEST HEADER 👈
            headers = {
                "Authorization": f"Bearer {self.hf_token}",  # ← YOUR API KEY USED HERE FOR AUTHENTICATION
                "Content-Type": "application/json"
            }
            
            # Example prompt for text rewriting
            prompt = f"Rewrite the following text in a {tone.lower()} tone: {text}"
            
            # Using a general text generation model (you can change this to any model you prefer)
            api_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_length": len(text) + 100,
                    "temperature": 0.7
                }
            }
            
            response = requests.post(api_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    generated_text = result[0].get('generated_text', '')
                    # Extract only the rewritten part (remove the prompt)
                    if prompt in generated_text:
                        rewritten = generated_text.replace(prompt, '').strip()
                        return rewritten if rewritten else text
                return text
            else:
                st.warning(f"Hugging Face API returned status {response.status_code}. Using fallback method.")
                return None
                
        except Exception as e:
            st.warning(f"Hugging Face API failed: {str(e)}. Using fallback method.")
            return None
    
    # Granite rewrite method temporarily disabled
    # def _granite_rewrite(self, text, tone):
    #     """Use IBM Granite model for text rewriting"""
    #     pass
    
    def _rule_based_rewrite(self, text, tone):
        """Fallback rule-based text rewriting"""
        try:
            # Simple rule-based tone adaptation for fast processing
            if tone == "Suspenseful":
                sentences = text.split('. ')
                rewritten_sentences = []
                for sentence in sentences:
                    if sentence.strip():
                        rewritten = sentence.strip()
                        if not sentence.endswith(('!', '?', '.')):
                            rewritten += '.'
                        rewritten_sentences.append(rewritten)
                
                rewritten = '. '.join(rewritten_sentences)
                rewritten = rewritten.replace('. ', '... ')
                return f"What you're about to discover will change everything. {rewritten} The mystery deepens..."
            
            elif tone == "Inspiring":
                rewritten = text.replace('.', '!')
                return f"Believe in the power of your dreams! {rewritten} You have the strength to achieve anything you set your mind to!"
            
            else:  # Neutral
                return text.replace('!', '.').replace('...', '.')
                
        except Exception as e:
            st.error(f"Rule-based rewriting failed: {str(e)}")
            return text
    
    def text_to_speech(self, text, voice='en-US_AllisonV3Voice'):
        """Convert text to speech using IBM Watson TTS or gTTS as fallback"""
        if self.watson_available:
            try:
                response = self.tts.synthesize(
                    text,
                    voice=voice,
                    accept='audio/mp3'
                ).get_result()
                
                return response.content
            except Exception as e:
                st.error(f"Watson TTS failed: {str(e)}. Falling back to Google TTS...")
        
        # Use Edge TTS (Microsoft Azure voices - free and high quality)
        try:
            st.info(f"🔄 Using Microsoft Edge TTS with {voice} voice")
            
            # Use asyncio to run Edge TTS
            async def generate_edge_tts():
                communicate = edge_tts.Communicate(text, voice)
                audio_data = b""
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_data += chunk["data"]
                return audio_data
            
            # Run the async function
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                audio_content = loop.run_until_complete(generate_edge_tts())
                loop.close()
                
                if audio_content:
                    st.success(f"✅ Generated audio with {voice}")
                    return audio_content
                else:
                    raise Exception("No audio data generated")
                    
            except Exception as e:
                st.error(f"Edge TTS failed: {str(e)}. Trying fallback...")
                raise e
            
        except Exception as e:
            # Fallback to pyttsx3 system voices
            try:
                st.info("🔄 Falling back to system TTS")
                engine = pyttsx3.init()
                voices = engine.getProperty('voices')
                
                if voices:
                    # Use first available voice
                    engine.setProperty('voice', voices[0].id)
                
                # Create temporary file
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                    temp_path = tmp_file.name
                
                engine.save_to_file(text, temp_path)
                engine.runAndWait()
                
                with open(temp_path, 'rb') as audio_file:
                    audio_content = audio_file.read()
                
                import os
                try:
                    os.unlink(temp_path)
                except:
                    pass
                
                return audio_content
                
            except Exception as e2:
                # Final fallback to gTTS
                try:
                    st.info("🔄 Final fallback to Google TTS")
                    tts = gTTS(text=text, lang='en', slow=False)
                    audio_buffer = BytesIO()
                    tts.write_to_fp(audio_buffer)
                    audio_buffer.seek(0)
                    return audio_buffer.getvalue()
                except Exception as e3:
                    st.error(f"All TTS methods failed: {str(e3)}")
                    return None
    
    def create_download_link(self, audio_content, filename):
        """Create download link for audio file"""
        if audio_content:
            b64 = base64.b64encode(audio_content).decode()
            href = f'<a href="data:audio/mp3;base64,{b64}" download="{filename}">📥 Download MP3</a>'
            return href
        return None

def main():
    # Header
    st.markdown('<h1 class="main-header">🎧 EchoVerse</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Transform your text into expressive audiobooks with AI</p>', unsafe_allow_html=True)
    
    # Initialize EchoVerse
    if 'echoverse' not in st.session_state:
        st.session_state.echoverse = EchoVerse()
    
    echoverse = st.session_state.echoverse
    
    # Sidebar for navigation and settings
    with st.sidebar:
        st.markdown("### 🎛️ Controls")
        
        # Voice selection
        if st.session_state.echoverse.watson_available:
            voice_options = {
                "Allison (US Female)": "en-US_AllisonV3Voice",
                "Lisa (US Female)": "en-US_LisaV3Voice", 
                "Michael (US Male)": "en-US_MichaelV3Voice"
            }
        else:
            # Edge TTS voice options (Microsoft Azure voices - free)
            voice_options = {
                "Aria (US Female)": "en-US-AriaNeural",
                "Jenny (US Female)": "en-US-JennyNeural",
                "Guy (US Male)": "en-US-GuyNeural",
                "Davis (US Male)": "en-US-DavisNeural",
                "Libby (UK Female)": "en-GB-LibbyNeural",
                "Ryan (UK Male)": "en-GB-RyanNeural",
                "Natasha (AU Female)": "en-AU-NatashaNeural",
                "William (AU Male)": "en-AU-WilliamNeural"
            }
        
        selected_voice_name = st.selectbox("🎤 Select Voice", list(voice_options.keys()))
        selected_voice = voice_options[selected_voice_name]
        
        # Tone selection
        tone = st.selectbox("🎭 Select Tone", ["Neutral", "Suspenseful", "Inspiring"])
        
        st.markdown("---")
        st.markdown("### 📋 Features")
        st.markdown("""
        ✅ **Tone-Adaptive Rewriting**  
        ✅ **High-Quality Voice Narration**  
        ✅ **Downloadable MP3 Output**  
        ✅ **Side-by-Side Comparison**  
        ✅ **Streamlit Interface**
        """)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📝 Input Text")
        
        # Text input options
        input_method = st.radio("Choose input method:", ["Paste Text", "Upload File"])
        
        original_text = ""
        
        if input_method == "Paste Text":
            original_text = st.text_area(
                "Enter your text here:",
                height=300,
                placeholder="Paste your text here to convert it into an audiobook..."
            )
        else:
            uploaded_file = st.file_uploader("Upload a text file", type=['txt'])
            if uploaded_file is not None:
                original_text = str(uploaded_file.read(), "utf-8")
                st.text_area("Uploaded text:", value=original_text, height=300, disabled=True)
    
    with col2:
        st.markdown("### 🎨 Tone-Adapted Text")
        
        if original_text:
            if st.button("🔄 Rewrite with Selected Tone", key="rewrite_btn"):
                with st.spinner(f"Rewriting text in {tone} tone..."):
                    rewritten_text = echoverse.rewrite_text_with_tone(original_text, tone)
                    st.session_state.rewritten_text = rewritten_text
            
            if 'rewritten_text' in st.session_state:
                st.text_area(
                    f"Text rewritten in {tone} tone:",
                    value=st.session_state.rewritten_text,
                    height=300,
                    disabled=True
                )
        else:
            st.info("👈 Enter or upload text to see the tone-adapted version here")
    
    # Text comparison section
    if original_text and 'rewritten_text' in st.session_state:
        st.markdown("---")
        st.markdown("### 📊 Side-by-Side Comparison")
        
        comp_col1, comp_col2 = st.columns(2)
        
        with comp_col1:
            st.markdown('<div class="text-comparison">', unsafe_allow_html=True)
            st.markdown("**Original Text:**")
            st.write(original_text[:500] + "..." if len(original_text) > 500 else original_text)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with comp_col2:
            st.markdown('<div class="text-comparison">', unsafe_allow_html=True)
            st.markdown(f"**{tone} Tone:**")
            st.write(st.session_state.rewritten_text[:500] + "..." if len(st.session_state.rewritten_text) > 500 else st.session_state.rewritten_text)
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Audio generation section
    if 'rewritten_text' in st.session_state:
        st.markdown("---")
        st.markdown('<div class="audio-player">', unsafe_allow_html=True)
        st.markdown("### 🎵 Audio Generation")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button("🎤 Generate Audio", key="generate_audio"):
                with st.spinner("Converting text to speech..."):
                    audio_content = echoverse.text_to_speech(
                        st.session_state.rewritten_text, 
                        selected_voice
                    )
                    
                    if audio_content:
                        st.session_state.audio_content = audio_content
                        st.success("✅ Audio generated successfully!")
                    else:
                        st.error("❌ Audio generation failed")
        
        # Audio player and download
        if 'audio_content' in st.session_state:
            st.markdown("### 🎧 Your Audiobook")
            
            # Create temporary file for audio playback
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tmp_file.write(st.session_state.audio_content)
                tmp_file_path = tmp_file.name
            
            # Audio player
            st.audio(st.session_state.audio_content, format='audio/mp3')
            
            # Download button
            download_link = echoverse.create_download_link(
                st.session_state.audio_content, 
                f"echoverse_audiobook_{tone.lower()}.mp3"
            )
            
            if download_link:
                st.markdown(download_link, unsafe_allow_html=True)
            
            # Clean up temporary file
            try:
                os.unlink(tmp_file_path)
            except:
                pass
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem;">
        <p>🎧 <strong>EchoVerse</strong> - Transforming text into expressive audiobooks with AI</p>
        <p>Built with ❤️ using Streamlit, IBM Watson, and Hugging Face Transformers</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()