## VibeForge – AI Branding Studio (GenAI Forge Hackathon)

VibeForge is a FastAPI-powered branding assistant that helps startups and creators:

- **Generate brand names and taglines**
- **Get platform-specific content ideas**
- **Run quick sentiment analysis on copy**
- **Create logo briefs that can be sent to Stable Diffusion / IBM image models**

The project is wired so you can easily plug in **Gemini**, **IBM AI**, **Stable Diffusion**, or **Hugging Face** by adding API calls in `services/ai_brain.py`.

---

### 1. Prerequisites (Windows)

- **Python 3.10+** installed from `python.org` (check “Add python.exe to PATH” during install)
- PowerShell

Check Python:

```powershell
python --version
```

If that fails, try:

```powershell
py --version
```

---

### 2. Setup commands (run in PowerShell)

```powershell
cd "C:\Users\kaver\OneDrive\Desktop\hacakthon"

# Create virtualenv (pick the first one that works on your machine)
python -m venv .venv
# or
py -3 -m venv .venv

# Activate venv
.venv\Scripts\activate

# Upgrade pip + install deps
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Optional: copy `.env.example` to `.env` and add your keys (Gemini / HF / IBM).

---

### 3. Run the app

```powershell
cd "C:\Users\kaver\OneDrive\Desktop\hacakthon"
.venv\Scripts\activate
uvicorn main:app --reload
```

Then open `http://127.0.0.1:8000` in your browser.

You’ll see a **single-page UI** with 4 panels:

- **Brand identity** → `/api/brand`
- **Content ideas** → `/api/content`
- **Sentiment analysis** → `/api/sentiment`
- **Logo brief & preview** → `/api/logo`

---

### 4. Where to plug real AI providers

All AI logic is centralized in:

- `services/ai_brain.py`

You can:

- Replace `_call_dummy_llm` with a real **Gemini** call (via REST API)
- Use **Hugging Face Inference API** for sentiment or text gen
- Call **Stable Diffusion / IBM image APIs** inside `generate_logo_prompt` or the `/api/logo` endpoint

This keeps the **demo working even without keys**, while letting you show judges clear extension points for production.

