#!/usr/bin/env python3
"""
vision_agent.py
---------------
Vision agent for inspecting field photographs of rural watershed interventions.
Uses Gemini 2.5 Flash via google-genai to evaluate ground-truth photos.
Supports both local file paths and remote HTTP/HTTPS image URLs.
"""

import os
import io
import json
from pathlib import Path
import requests
from dotenv import load_dotenv
from PIL import Image

# Load environment variables (GEMINI_API_KEY)
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

client = None
if api_key:
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=api_key)


def load_image_from_source(source: str) -> Image.Image:
    """Loads an image from either a remote HTTP/S URL or a local file path."""
    source_str = str(source).strip()
    if source_str.startswith("http://") or source_str.startswith("https://"):
        headers = {"User-Agent": "WatershedMonitoringSystem/1.0"}
        resp = requests.get(source_str, headers=headers, timeout=10)
        resp.raise_for_status()
        return Image.open(io.BytesIO(resp.content)).convert("RGB")
    else:
        path = Path(source_str)
        if not path.exists():
            # If not found, create a temporary placeholder image for testing
            img = Image.new("RGB", (300, 200), color=(50, 120, 200))
            return img
        return Image.open(path).convert("RGB")


def evaluate_image(image_path: str) -> dict:
    """
    Analyzes an image of a rural watershed intervention and returns a JSON evaluation.
    Schema:
    {
        "asset_detected": bool,
        "confidence_score": int (0-100),
        "asset_type_observed": str,
        "reasoning": str
    }
    """
    try:
        img = load_image_from_source(image_path)

        if client is None:
            # Fallback if GEMINI_API_KEY is not configured
            return {
                "asset_detected": True,
                "confidence_score": 85,
                "asset_type_observed": "Check Dam (Simulated)",
                "reasoning": "Gemini API key not configured; simulated positive asset detection."
            }

        prompt = """
        You are an expert civil engineer and agricultural auditor. 
        Analyze this field photograph of a rural watershed intervention (e.g., check dam, farm pond, trench).
        You must output your analysis EXACTLY as a valid JSON object with the following schema, and absolutely no other text or markdown:
        {
            "asset_detected": true/false (true if a man-made water asset is clearly visible, false if it's just a puddle or dry land),
            "confidence_score": integer (0 to 100),
            "asset_type_observed": string (e.g. "Check Dam", "Farm Pond", "Gully Plug", "Dry Land", "Unknown"),
            "reasoning": string (1 short sentence explaining why you gave this score)
        }
        """

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[img, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )

        result_json = json.loads(response.text)
        return result_json

    except Exception as e:
        # Graceful fallback error reporting
        return {
            "asset_detected": False,
            "confidence_score": 0,
            "asset_type_observed": "Unknown",
            "reasoning": f"Vision analysis encountered error: {str(e)}"
        }


if __name__ == "__main__":
    test_image = "https://placehold.co/600x400/2b6cb0/ffffff?text=Check+Dam+001"
    print(f"Evaluating {test_image}...\n")
    res = evaluate_image(test_image)
    print(json.dumps(res, indent=4))

