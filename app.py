import base64
import json
import os
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google import genai
from google.genai import types

app = FastAPI(title="Phishing Email Visual Detector")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paste your free Gemini API key here
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are an expert cybersecurity analyst evaluating images of emails or SMS texts for phishing, scams, or malicious intent.

Analyze visual layout, sender addresses, urgency cues, formatting glitches, brand impersonations, link text, and request types.

Return ONLY a raw valid JSON object with the following structure:
{
  "scam_score": 85,
  "is_scam": true,
  "threat_level": "High",
  "summary": "Brief explanation of why this email is suspicious or safe.",
  "flagged_indicators": ["List of specific visual or textual red flags identified"]
}
"""

@app.post("/analyze")
async def analyze_email(file: UploadFile = File(...)):
    try:
        contents = await file.read()

        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=[
                types.Part.from_bytes(
                    data=contents,
                    mime_type=file.content_type or "image/png",
                ),
                "Analyze this screenshot based on the system instructions. Is it a scam or phishing attempt?"
            ],
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
            ),
        )
        
        parsed_data = json.loads(response.text)
        return JSONResponse(content=parsed_data)
    
    except Exception as e:
        print(f"\n[GEMINI ERROR]: {type(e).__name__} - {str(e)}\n")
        return JSONResponse(status_code=500, content={"error": str(e)})

from fastapi.staticfiles import StaticFiles
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)