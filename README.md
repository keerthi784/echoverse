# 🎧 EchoVerse - AI-Powered Audiobook Creation Tool

Transform your text into expressive, downloadable audiobooks with AI-powered tone adaptation and high-quality voice narration.

## ✨ Features

- **🎭 Tone-Adaptive Text Rewriting**: Rewrites input text into Neutral, Suspenseful, or Inspiring tones using AI models
- **🎤 High-Quality Voice Narration**: Converts text to natural-sounding audio using IBM Watson Text-to-Speech
- **📥 Downloadable MP3 Output**: Listen directly in the app and download audiobooks for offline use
- **📊 Side-by-Side Text Comparison**: Compare original and tone-adapted text easily
- **🎨 Beautiful Streamlit Interface**: Modern, intuitive UI with gradient designs and smooth interactions
- **📝 Flexible Text Input**: Paste text directly or upload .txt files
- **🎤 Multiple Voice Options**: Choose from Lisa, Michael, or Allison voices

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- IBM Watson Text-to-Speech API credentials

### Installation

1. **Clone or download the project**
   ```bash
   cd EchoVerse
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API credentials**
   
   Edit the `.env` file and add your IBM Watson credentials:
   ```env
   IBM_WATSON_API_KEY=your_actual_api_key_here
   IBM_WATSON_URL=your_watson_service_url_here
   ```

   To get IBM Watson credentials:
   - Go to [IBM Cloud](https://cloud.ibm.com/)
   - Create a Text to Speech service
   - Copy your API key and service URL

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Open your browser**
   
   The app will automatically open at `http://localhost:8501`

## 🎯 How to Use

1. **Input Text**: Either paste your text or upload a .txt file
2. **Select Tone**: Choose from Neutral, Suspenseful, or Inspiring
3. **Select Voice**: Pick your preferred voice (Lisa, Michael, or Allison)
4. **Rewrite Text**: Click "Rewrite with Selected Tone" to transform your text
5. **Generate Audio**: Click "Generate Audio" to create the audiobook
6. **Listen & Download**: Play the audio in-browser or download as MP3

## 🛠️ Technologies Used

- **Frontend**: Streamlit with custom CSS
- **AI Model**: Hugging Face Transformers (IBM Granite model compatible)
- **Text-to-Speech**: IBM Watson Text-to-Speech
- **Audio Processing**: PyDub
- **Environment Management**: python-dotenv

## 📁 Project Structure

```
EchoVerse/
├── app.py              # Main application file
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (API keys)
├── README.md          # This file
└── venv/              # Virtual environment
```

## 🔧 Configuration

### Voice Options
- **Allison**: US Female voice (en-US_AllisonV3Voice)
- **Lisa**: US Female voice (en-US_LisaV3Voice)  
- **Michael**: US Male voice (en-US_MichaelV3Voice)

### Tone Options
- **Neutral**: Clear, professional tone
- **Suspenseful**: Creates intrigue and suspense
- **Inspiring**: Motivational and uplifting tone

## 🚨 Troubleshooting

### Common Issues

1. **Watson TTS not working**
   - Verify your API credentials in `.env`
   - Check your IBM Cloud service is active
   - Ensure you have sufficient API quota

2. **Model loading errors**
   - Check internet connection for model download
   - Ensure sufficient disk space
   - Try restarting the application

3. **Audio playback issues**
   - Check browser audio permissions
   - Try downloading the MP3 file directly
   - Ensure speakers/headphones are connected

### Getting Help

If you encounter issues:
1. Check the console output for error messages
2. Verify all dependencies are installed correctly
3. Ensure your API credentials are valid

## 🎨 Customization

You can customize the application by:
- Modifying the CSS styles in `app.py`
- Adding new voice options in the voice_options dictionary
- Implementing additional tone types
- Integrating different AI models

## 📝 License

This project is for educational and demonstration purposes. Please ensure you comply with IBM Watson's terms of service when using their APIs.

## 🤝 Contributing

Feel free to fork this project and submit pull requests for improvements!

---

**Built with ❤️ using Streamlit, IBM Watson, and Hugging Face Transformers**
