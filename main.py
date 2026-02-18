from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional

from services.ai_brain import (
    generate_brand_name_and_tagline,
    generate_content_ideas,
    analyze_sentiment,
    generate_logo_prompt,
    generate_logo_image,
)


app = FastAPI(title="VibeForge - AI Branding Studio")

# Static & templates (for simple hackathon-friendly full-stack app)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


class BrandRequest(BaseModel):
    industry: str
    vibe: str
    keywords: List[str] = []


class ContentRequest(BaseModel):
    brand_name: str
    platform: str  # e.g. "instagram", "linkedin", "website"
    goal: str
    tone: str


class SentimentRequest(BaseModel):
    text: str


class LogoRequest(BaseModel):
    brand_name: str
    vibe: str
    colors: Optional[List[str]] = None


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """
    Simple UI so judges can try the product immediately.
    """
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/brand")
async def api_brand(req: BrandRequest):
    """
    Generate brand name + tagline and some quick positioning notes.
    Ties into Gemini / IBM / HuggingFace via the services layer.
    """
    result = await generate_brand_name_and_tagline(
        industry=req.industry, vibe=req.vibe, keywords=req.keywords
    )
    return result


@app.post("/api/content")
async def api_content(req: ContentRequest):
    ideas = await generate_content_ideas(
        brand_name=req.brand_name,
        platform=req.platform,
        goal=req.goal,
        tone=req.tone,
    )
    return {"ideas": ideas}


@app.post("/api/sentiment")
async def api_sentiment(req: SentimentRequest):
    score = await analyze_sentiment(req.text)
    return score


@app.post("/api/logo")
async def api_logo(req: LogoRequest):
    """
    For hackathon, we usually just need a strong prompt + placeholder image url.
    You can later swap logo_prompt -> Stable Diffusion / IBM gen image.
    """
    prompt = await generate_logo_prompt(
        brand_name=req.brand_name,
        vibe=req.vibe,
        colors=req.colors or [],
    )
    # Try to generate a real logo via Hugging Face; if it fails, fall back to placeholder
    image_b64 = await generate_logo_image(prompt)
    return {
        "prompt": prompt,
        "preview_url": "https://placehold.co/600x400?text=AI+Logo+Preview",
        "image_data": image_b64,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

