# 🌉 AI Voice Bridge

<p align="center">
  <img src="assets/ai-voice-bridge-banner.png" alt="AI Voice Bridge Banner" width="100%">
</p>

<p align="center">
  **Breaking Language Barriers, Empowering Human Conversations.**
</p>

<p align="center">
  An AI-powered multilingual customer support assistant that helps employees communicate confidently across language barriers.
</p>

---

## 🚀 Project Overview

AI Voice Bridge is a two-way multilingual voice assistant designed to help customer support employees communicate with customers who speak different languages.

It translates customer messages into the employee's preferred language and helps employees respond in English, while keeping the human employee in control of every conversation.

## 🌍 Supported Languages

- English
- Malayalam
- Hindi
- Tamil
- Kannada
- Telugu
- Bengali

## ✨ Key Features

- **Two-Way Communication:** Supports communication between customers and employees.
- **Speech-to-Text:** Converts spoken messages into text.
- **Multilingual Translation:** Helps users understand messages in their preferred language.
- **AI Reply Suggestions:** Provides suggested customer-support responses.
- **Text-to-Speech:** Converts translated text into speech.
- **Human-in-the-Loop:** Employees can review, edit, approve, or reject suggested responses.
- **English Learning Support:** Helps employees improve their English communication.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| AI Suggestions | Google Gemini |
| Speech-to-Text | Groq Whisper |
| Translation | MyMemory |
| Text-to-Speech | Google Text-to-Speech (gTTS) |
| Containerization | Docker, Docker Compose |

## 🏗️ Project Structure

```text
AI-Voice-Bridge/
│
├── assets/
│   └── ai-voice-bridge-banner.png
│
├── templates/
│   └── index.html
│
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/athilanowrin/AI-Voice-Bridge.git
cd AI-Voice-Bridge
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your own API credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
GEMINI_MODEL=gemini-2.5-flash
GROQ_MODEL=whisper-large-v3
```

**Security:** Never upload your `.env` file or API keys to GitHub.

### 5. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://localhost:5000
```

## 🐳 Run with Docker

Make sure Docker Desktop is running.

Build and start the application:

```bash
docker compose up --build
```

Open:

```text
http://localhost:5000
```

Stop the container:

```bash
docker compose down
```

## 🎯 Target Users

- Customer support teams
- BPO and call centre employees
- Multilingual service teams
- Small and medium-sized businesses
- Employees who need language assistance during customer conversations

## 💡 Our Vision

We believe language should never be a barrier to providing excellent customer support.

AI Voice Bridge aims to make multilingual customer communication more accessible, inclusive, and effective while empowering employees with AI assistance.

## 🔮 Future Improvements

- More Indian and international languages
- Improved live voice conversation support
- Better accent recognition
- Additional translation providers and fallback services
- Integration with customer relationship management platforms

## 👩‍💻 Author

**Athila Nowrin**

GitHub: [@athilanowrin](https://github.com/athilanowrin)

## 📜 License

This project is developed as a hackathon project. A formal open-source license has not yet been selected.
