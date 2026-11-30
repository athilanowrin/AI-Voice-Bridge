<p align="center">
  <img src="assets/ai-voice-bridge-banner.png" alt="AI Voice Bridge Banner" width="100%">
</p>
# AI Voice Bridge

### Breaking Language Barriers, Empowering Human Conversations.

AI Voice Bridge is a multilingual AI-powered customer support assistant designed to help employees communicate with customers across language barriers.

The application supports two-way communication between customers and employees using speech recognition, translation, AI-generated reply suggestions, and text-to-speech.

## Supported Languages

- English
- Malayalam
- Hindi
- Tamil
- Kannada
- Telugu
- Bengali

## Key Features

- Two-way multilingual communication
- Customer and employee language selection
- Speech-to-text transcription
- Translation between supported languages
- AI-generated customer support reply suggestions
- Editable reply suggestions
- Text-to-speech playback
- Business-specific support suggestions
- Browser-based speech recognition where supported

## Technology Stack

- Python
- Flask
- Google Gemini API
- Groq Whisper API
- MyMemory Translation API
- Google Text-to-Speech (gTTS)
- HTML, CSS and JavaScript
- Docker

## Project Structure

```text
AI-Voice-Bridge/
│
├── app.py
├── app_backup.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
│
└── templates/
    └── index.html
```

## Prerequisites

- Python 3.11 or later
- Docker Desktop (for Docker setup)
- Gemini API key
- Groq API key

## Local Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Voice-Bridge
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy `.env.example` and rename the copy to `.env`.

Add your API keys to `.env`:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key

GEMINI_MODEL=gemini-2.5-flash
GROQ_MODEL=whisper-large-v3
```

Never upload your `.env` file or share your API keys publicly.

### 6. Run the application

```bash
python app.py
```

Open the application:

http://127.0.0.1:5000

## Docker Setup

Make sure Docker Desktop is running.

Configure your local `.env` file before starting the application.

Build and start:

```bash
docker compose up --build
```

Open:

http://localhost:5000

Stop the container:

```bash
docker compose down
```

## API Endpoints

| Endpoint | Purpose |
|---|---|
| `/` | Main application |
| `/api/status` | Application status |
| `/api/languages` | Supported languages |
| `/api/business-types` | Business categories |
| `/api/transcribe` | Speech transcription |
| `/api/translate` | Text translation |
| `/api/speak` | Text-to-speech |
| `/api/suggestions` | Customer support reply suggestions |

## Security

- API keys are stored in environment variables.
- `.env` is excluded through `.gitignore`.
- `.env.example` contains configuration placeholders only.
- Do not commit API keys, passwords, or private credentials.

## Project Purpose

AI Voice Bridge aims to empower customer support employees to communicate confidently with customers in their preferred languages without requiring fluency in English.

**The goal is to assist human employees, not replace them.**

---

Built for the Scaler × Wispr Flow Hackathon.
