
import os
import json
import re
from io import BytesIO
from urllib.parse import quote
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

from flask import (
    Flask, jsonify, request, render_template, send_file
)
from dotenv import load_dotenv
from gtts import gTTS
from groq import Groq

try:
    from google import genai
except ImportError:
    genai = None


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024

LANGUAGES = {
    "English": "en",
    "Malayalam": "ml",
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn",
    "Telugu": "te",
    "Bengali": "bn"
}

BUSINESS_TYPES = [
    "Supermarket",
    "Retail Store",
    "Restaurant",
    "Hotel",
    "Pharmacy",
    "Electronics Store",
    "Customer Support Centre",
    "Other Business"
]


# --------------------------------------------------
# API CONFIGURATION
# --------------------------------------------------

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
).strip()

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "whisper-large-v3"
).strip()


# --------------------------------------------------
# GEMINI CLIENT
# --------------------------------------------------

gemini_client = None

if GEMINI_API_KEY and genai:
    try:
        gemini_client = genai.Client(
            api_key=GEMINI_API_KEY
        )
        print("Gemini AI initialized successfully.")
    except Exception as error:
        print("Gemini initialization error:", error)
else:
    print("Gemini API key or package is missing.")


# --------------------------------------------------
# GROQ CLIENT
# --------------------------------------------------

groq_client = None

if GROQ_API_KEY:
    try:
        groq_client = Groq(
            api_key=GROQ_API_KEY
        )
        print("Groq Speech-to-Text initialized successfully.")
    except Exception as error:
        print("Groq initialization error:", error)
else:
    print("Groq API key is missing.")


# --------------------------------------------------
# HOME AND STATUS
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/status")
def status():
    return jsonify({
        "project": "AI Voice Bridge",
        "status": "running",
        "version": "9.0",
        "ai_available": gemini_client is not None,
        "speech_to_text_available": groq_client is not None,
        "translation_service": "MyMemory",
        "speech_service": "Google Text-to-Speech",
        "supported_languages": len(LANGUAGES)
    })


@app.route("/api/languages")
def languages():
    return jsonify({
        "languages": list(LANGUAGES.keys())
    })


@app.route("/api/business-types")
def business_types():
    return jsonify({
        "business_types": BUSINESS_TYPES
    })


# --------------------------------------------------
# GROQ WHISPER SPEECH-TO-TEXT
# --------------------------------------------------

@app.route("/api/transcribe", methods=["POST"])
def transcribe():

    if not groq_client:
        return jsonify({
            "error": "Groq API key is missing. Check your .env file."
        }), 503

    audio_file = request.files.get("audio")
    language = request.form.get("language", "English")

    if not audio_file:
        return jsonify({
            "error": "No audio file received."
        }), 400

    if language not in LANGUAGES:
        return jsonify({
            "error": "Unsupported language."
        }), 400

    try:
        audio_data = audio_file.read()

        if not audio_data:
            return jsonify({
                "error": "Audio recording is empty."
            }), 400

        if len(audio_data) > 15 * 1024 * 1024:
            return jsonify({
                "error": "Audio is too large. Maximum 15 MB."
            }), 413

        filename = audio_file.filename or "recording.webm"
        content_type = (
            audio_file.content_type or "audio/webm"
        )

        result = groq_client.audio.transcriptions.create(
            file=(
                filename,
                audio_data,
                content_type
            ),
            model=GROQ_MODEL,
            language=LANGUAGES[language],
            response_format="json",
            temperature=0.0
        )

        transcript = (result.text or "").strip()

        if not transcript:
            return jsonify({
                "error": "No speech detected. Please try again."
            }), 422

        return jsonify({
            "text": transcript,
            "language": language,
            "mode": "Groq Whisper"
        })

    except Exception as error:
        print("Groq transcription error:", error)

        return jsonify({
            "error": (
                "Groq transcription failed. Check API key, "
                "usage limits, internet and audio format."
            )
        }), 500


# --------------------------------------------------
# TRANSLATION API
# --------------------------------------------------

@app.route("/api/translate", methods=["POST"])
def translate():

    data = request.get_json(silent=True) or {}

    text = str(data.get("text", "")).strip()
    source = data.get("source_language")
    target = data.get("target_language")

    if not text:
        return jsonify({
            "error": "Please enter a message first."
        }), 400

    if len(text) > 3000:
        return jsonify({
            "error": "Message is too long. Maximum 3000 characters."
        }), 400

    if source not in LANGUAGES or target not in LANGUAGES:
        return jsonify({
            "error": "Invalid language selection."
        }), 400

    if source == target:
        return jsonify({
            "translated_text": text,
            "mode": "same language"
        })

    try:
        url = (
            "https://api.mymemory.translated.net/get"
            f"?q={quote(text)}"
            f"&langpair={LANGUAGES[source]}|{LANGUAGES[target]}"
        )

        req = Request(
            url,
            headers={
                "User-Agent": "AI-Voice-Bridge/9.0"
            }
        )

        with urlopen(req, timeout=20) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        translated = (
            result.get("responseData", {})
            .get("translatedText", "")
        )

        if result.get("responseStatus") != 200 or not translated:
            return jsonify({
                "error": "Translation service could not translate this message."
            }), 503

        return jsonify({
            "translated_text": translated,
            "mode": "MyMemory"
        })

    except (HTTPError, URLError, TimeoutError) as error:
        print("Translation connection error:", error)

        return jsonify({
            "error": "Translation service unavailable. Check internet."
        }), 503

    except Exception as error:
        print("Translation error:", error)

        return jsonify({
            "error": "Unexpected translation error."
        }), 500


# --------------------------------------------------
# TEXT-TO-SPEECH
# --------------------------------------------------

@app.route("/api/speak", methods=["POST"])
def speak():

    data = request.get_json(silent=True) or {}

    text = str(data.get("text", "")).strip()
    language = data.get("language", "")

    if not text:
        return jsonify({
            "error": "Text is required."
        }), 400

    if len(text) > 3000:
        return jsonify({
            "error": "Text is too long."
        }), 400

    if language not in LANGUAGES:
        return jsonify({
            "error": "Unsupported language."
        }), 400

    try:
        audio = BytesIO()

        tts = gTTS(
            text=text,
            lang=LANGUAGES[language],
            slow=False
        )

        tts.write_to_fp(audio)
        audio.seek(0)

        return send_file(
            audio,
            mimetype="audio/mpeg",
            as_attachment=False,
            download_name="voice-bridge.mp3"
        )

    except Exception as error:
        print("TTS error:", error)

        return jsonify({
            "error": "Could not generate audio. Check internet."
        }), 503


# --------------------------------------------------
# FALLBACK SUGGESTIONS
# --------------------------------------------------

def fallback_suggestions(message, business):

    msg = message.lower()

    if business == "Supermarket":
        if any(word in msg for word in [
            "price", "cost", "how much", "rate"
        ]):
            category = "Product price enquiry"
            replies = [
                "Let me check the current price for you.",
                "Which brand or size are you looking for?",
                "I will confirm the price before you make a purchase."
            ]

        elif any(word in msg for word in [
            "stock", "available", "availability", "rice"
        ]):
            category = "Product availability"
            replies = [
                "Let me check the availability for you.",
                "Could you please tell me the quantity you need?",
                "I will confirm the stock with our store team."
            ]

        else:
            category = "Supermarket enquiry"
            replies = [
                "Welcome! How can I help you with your shopping?",
                "Could you please share a few more details?",
                "I will be happy to assist you."
            ]

    elif business == "Restaurant":
        category = "Restaurant enquiry"
        replies = [
            "Welcome! Would you like to see our menu?",
            "Let me check the availability of that dish.",
            "How many people would you like to reserve a table for?"
        ]

    elif business == "Hotel":
        category = "Hotel enquiry"
        replies = [
            "Thank you for contacting us. What dates are you planning to stay?",
            "Let me check the room availability for you.",
            "How many guests will be staying?"
        ]

    elif business == "Pharmacy":
        category = "Pharmacy enquiry"
        replies = [
            "Let me check the availability of the requested product.",
            "Could you please confirm the product name?",
            "I can help you contact the pharmacist for further information."
        ]

    elif business == "Retail Store":
        category = "Retail product enquiry"
        replies = [
            "Which product, size or colour are you looking for?",
            "Let me check the available options for you.",
            "Would you like information about similar products?"
        ]

    elif business == "Electronics Store":
        category = "Electronics enquiry"
        replies = [
            "Which model are you interested in?",
            "Let me check the product specifications for you.",
            "Would you like information about the warranty?"
        ]

    elif business == "Customer Support Centre":
        category = "Customer support enquiry"
        replies = [
            "Thank you for contacting us. How can I assist you?",
            "I understand your concern. Let me check that for you.",
            "Could you please provide a little more information?"
        ]

    else:
        category = "General business enquiry"
        replies = [
            "Thank you for contacting us. How can I help you?",
            "Let me check that information for you.",
            "Could you please share a few more details?"
        ]

    return category, replies


# --------------------------------------------------
# GEMINI AI SUGGESTIONS
# --------------------------------------------------

def generate_ai_suggestions(message, business):

    if not gemini_client:
        raise RuntimeError("Gemini API is not configured.")

    prompt = f"""
You are a professional multilingual business
customer-support assistant.

Business type: {business}
Customer message: {message}

Generate exactly 3 different, natural, polite
and useful English customer-support replies.

Rules:
1. Replies must be relevant to the actual message.
2. Never invent stock, prices, bookings or business facts.
3. Do not claim an action has already happened.
4. Keep replies short and professional.
5. Return only valid JSON.

Required format:
{{
  "category": "short enquiry category",
  "suggestions": [
    "First reply",
    "Second reply",
    "Third reply"
  ]
}}
"""

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    raw = (response.text or "").strip()

    raw = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        raw,
        flags=re.IGNORECASE
    ).strip()

    result = json.loads(raw)

    category = result.get(
        "category",
        "Business enquiry"
    )

    suggestions = result.get("suggestions", [])

    if not isinstance(suggestions, list):
        raise ValueError("Invalid AI response.")

    suggestions = [
        str(item).strip()
        for item in suggestions
        if isinstance(item, str) and item.strip()
    ]

    if len(suggestions) < 3:
        raise ValueError("AI did not return three replies.")

    return category, suggestions[:3]


# --------------------------------------------------
# SUGGESTIONS API
# --------------------------------------------------

@app.route("/api/suggestions", methods=["POST"])
def suggestions():

    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()
    business = data.get("business_type", "Other Business")

    if not message:
        return jsonify({
            "error": "Enter a customer message first."
        }), 400

    if len(message) > 3000:
        return jsonify({
            "error": "Message is too long. Maximum 3000 characters."
        }), 400

    if business not in BUSINESS_TYPES:
        return jsonify({
            "error": "Invalid business type."
        }), 400

    try:
        category, replies = generate_ai_suggestions(
            message,
            business
        )

        return jsonify({
            "category": category,
            "business_type": business,
            "suggestions": replies,
            "mode": "Gemini AI",
            "note": "Review and edit every reply before approval."
        })

    except Exception as error:
        print("Gemini suggestion error:", error)

        category, replies = fallback_suggestions(
            message,
            business
        )

        return jsonify({
            "category": category,
            "business_type": business,
            "suggestions": replies,
            "mode": "Fallback suggestions",
            "note": "AI unavailable. These are rule-based suggestions. Review before use."
        })


# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

@app.errorhandler(413)
def request_too_large(error):
    return jsonify({
        "error": "Request too large. Maximum 15 MB."
    }), 413


@app.errorhandler(404)
def page_not_found(error):
    return jsonify({
        "error": "Requested resource was not found."
    }), 404


@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "error": "Internal server error."
    }), 500


# --------------------------------------------------
# APPLICATION START
# --------------------------------------------------

if __name__ == "__main__":

    port = int(os.getenv("PORT", "5000"))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
