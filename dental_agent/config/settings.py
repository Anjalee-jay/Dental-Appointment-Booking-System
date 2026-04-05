import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # project root
CSV_PATH = str(BASE_DIR / "doctor_availability.csv")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
if not GROQ_API_KEY:
    raise ValueError(
        "Missing GROQ_API_KEY. Add it to your .env file, for example: GROQ_API_KEY=your_real_key"
    )
if GROQ_API_KEY.lower() in {
    "your_real_groq_api_key",
    "your_groq_api_key_here",
    "your_real_xai_key",
    "api key",
    "your_api_key_here",
}:
    raise ValueError(
        "GROQ_API_KEY is still a placeholder. Replace it with your real key from https://console.groq.com/keys."
    )
MODEL_NAME = os.getenv("MODEL_NAME", "llama-3.1-8b-instant").strip() or "llama-3.1-8b-instant"
TEMPERATURE = float(os.getenv("TEMPERATURE", "0"))

VALID_SPECIALIZATIONS = [
    "general_dentist",
    "oral_surgeon",
    "orthodontist",
    "cosmetic_dentist",
    "prosthodontist",
    "pediatric_dentist",
    "emergency_dentist",
]

VALID_DOCTORS = [
    "john doe",
    "emily johnson",
    "sarah wilson",
    "jane smith",
    "michael green",
    "robert martinez",
    "lisa brown",
    "susan davis",
    "daniel miller",
    "kevin anderson",
]

DATE_FORMAT = "%m/%d/%Y %H:%M"
