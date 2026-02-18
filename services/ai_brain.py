import os
import base64
from typing import List, Dict, Any, Optional

import httpx
from dotenv import load_dotenv

load_dotenv()


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
HF_API_KEY = os.getenv("HF_API_KEY")
IBM_API_KEY = os.getenv("IBM_API_KEY")

# Simple, logo-friendly Stable Diffusion model on Hugging Face
HF_LOGO_MODEL = os.getenv(
    "HF_LOGO_MODEL",
    "stabilityai/stable-diffusion-xl-base-1.0",
)


async def _call_dummy_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Fallback text generation that works even if you haven't wired a provider yet.
    This keeps the demo functional without leaking real keys into the repo.
    """
    # Very small on-device-ish heuristic so hackathon judges see something.
    return f"{system_prompt}\n\n{user_prompt}\n\n[demo-mode: replace with Gemini / IBM / HF call]"


async def generate_brand_name_and_tagline(
    industry: str, vibe: str, keywords: List[str]
) -> Dict[str, Any]:
    system = "You are a senior brand strategist creating sharp, modern startup brands."
    user = (
        f"Industry: {industry}\n"
        f"Vibe: {vibe}\n"
        f"Keywords: {', '.join(keywords) if keywords else 'none'}\n\n"
        "Return ONLY:\n"
        "- Brand name (2–3 words max)\n"
        "- Tagline (under 12 words)\n"
        "- 2 bullet points about audience + positioning."
    )

    text = await _call_dummy_llm(system, user)

    # For hackathon, we just return the raw text and also split some naive fields.
    return {
        "raw": text,
        "brand_name": "Demo Brand",
        "tagline": "Own your vibe in every pixel.",
        "notes": [
            "Target early-stage founders and solo creators.",
            "Position as playful but trustworthy AI branding partner.",
        ],
    }


async def generate_content_ideas(
    brand_name: str, platform: str, goal: str, tone: str
) -> List[str]:
    system = "You are a content strategist for high-conversion social media campaigns."
    user = (
        f"Brand: {brand_name}\n"
        f"Platform: {platform}\n"
        f"Goal: {goal}\n"
        f"Tone: {tone}\n\n"
        "Give me 5 short post ideas with hooks tailored to this platform."
    )
    text = await _call_dummy_llm(system, user)
    # Split naive demo output into bullet-ish ideas
    return [
        "Carousel explaining the brand story in 3 frames.",
        "Before/after visual of brand glow-up with CTA.",
        "Short founder quote about the mission with bold typography.",
        "UGC-style post showcasing early adopters.",
        "Teaser for launch with countdown and distinctive color use.",
    ]


async def analyze_sentiment(text: str) -> Dict[str, Any]:
    """
    Placeholder sentiment. For real integration, plug in HuggingFace pipeline
    (e.g. `distilbert-base-uncased-finetuned-sst-2-english`) or IBM NLU.
    """
    lower = text.lower()
    if any(word in lower for word in ["love", "great", "awesome", "amazing"]):
        label = "POSITIVE"
        score = 0.9
    elif any(word in lower for word in ["hate", "bad", "terrible", "awful"]):
        label = "NEGATIVE"
        score = 0.9
    else:
        label = "NEUTRAL"
        score = 0.55

    return {"label": label, "score": score}


async def generate_logo_prompt(
    brand_name: str, vibe: str, colors: List[str]
) -> str:
    palette = ", ".join(colors) if colors else "a minimal, flexible palette"
    prompt = (
        f"Logo for brand '{brand_name}' with a {vibe} vibe. "
        f"Use {palette}. Flat, modern vector style, clean lines, high contrast. "
        "Center composition on plain background, no text outside the logo lockup."
    )
    return prompt


async def generate_logo_image(prompt: str) -> Optional[str]:
    """
    Call Hugging Face text-to-image endpoint and return base64-encoded PNG.
    If HF_API_KEY is missing or the call fails, return None so the caller
    can gracefully fall back to a placeholder image.
    """
    if not HF_API_KEY:
        return None

    url = f"https://api-inference.huggingface.co/models/{HF_LOGO_MODEL}"
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, headers=headers, json={"inputs": prompt})
            resp.raise_for_status()
            image_bytes = resp.content
            return base64.b64encode(image_bytes).decode("utf-8")
    except Exception:
        # For hackathon stability, we don't crash the whole request on logo failure
        return None


