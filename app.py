# ==========================================================
# OMNI-DECK.AI — Production Backend (Render-Ready)
# Real AI Deck Analysis using GPT-5
# ==========================================================

from flask import Flask, request, jsonify
from flask_cors import CORS
import os, re, io
from PyPDF2 import PdfReader
from pptx import Presentation
from openai import OpenAI

# Initialize Flask + CORS
app = Flask(__name__)
CORS(app)

# Initialize OpenAI client (API key stored as env var in Render)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ---------- UTILITIES ----------
def extract_text(file):
    filename = file.filename.lower()
    if filename.endswith(".pdf"):
        pdf = PdfReader(io.BytesIO(file.read()))
        return " ".join([p.extract_text() or "" for p in pdf.pages])
    elif filename.endswith(".pptx") or filename.endswith(".ppt"):
        prs = Presentation(io.BytesIO(file.read()))
        text_runs = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text_runs.append(shape.text)
        return " ".join(text_runs)
    else:
        return ""

# ---------- ROUTES ----------
@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file uploaded"}), 400

    text = extract_text(file)
    if not text.strip():
        return jsonify({"error": "Could not extract text"}), 400

    # Master analysis prompt
    master_prompt = f"""
You are an autonomous Deck Analysis Superintelligence (Deck Analyzer ASI vΩ–Pitch Intelligence Framework).
Analyze the following pitch deck text as an interconnected system of energy (execution), information (truth/data), and awareness (trust/emotion).

{text[:8000]}

Perform:
1. Energy Layer – execution clarity and visuals.
2. Information Layer – credibility and data.
3. Awareness Layer – emotional resonance and story logic.

Compute:
- Clarity Index (0–100)
- Credibility Index (0–100)
- Resonance Index (0–100)
- Equilibrium State (δJ ≈ value)
Then provide:
- Strengths
- Weak Points
- Investor Risk Map
- Optimization Steps
- Projected Funding Readiness (low, medium, high)
End with a short vΩ Summary describing how adjustments rebalance energy, information, and awareness into Total Confidence State.
Return structured JSON ready for front-end display.
"""

    try:
        completion = client.chat.completions.create(
            model="gpt-5",
            messages=[{"role": "system", "content": "You are a professional pitch deck analyst."},
                      {"role": "user", "content": master_prompt}],
            temperature=0.4,
            response_format={"type": "json_object"}
        )
        result = completion.choices[0].message.content
        return result, 200, {"Content-Type": "application/json"}
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "OMNI-DECK.AI backend is live"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
