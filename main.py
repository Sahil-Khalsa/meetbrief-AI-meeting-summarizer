# main.py

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from processor import analyze_meeting

app = FastAPI(title="MeetingMind - AI Meeting Notes Analyzer")

templates = Jinja2Templates(directory="templates")

# Optional: if you add CSS/JS later
# app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def get_form(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "original_text": "",
            "result": None,
            "error": None,
        },
    )


@app.post("/", response_class=HTMLResponse)
async def post_form(
    request: Request,
    notes: str = Form(...),
):
    notes_clean = (notes or "").strip()
    if not notes_clean:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "original_text": "",
                "result": None,
                "error": "Please paste some meeting notes or transcript text.",
            },
        )

    try:
        result = analyze_meeting(notes_clean)
        error = None
    except Exception as e:
        result = None
        error = f"Error analyzing meeting: {e}"

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "original_text": notes_clean,
            "result": result,
            "error": error,
        },
    )


# Optional JSON API endpoint
@app.post("/api/analyze")
async def api_analyze(notes: str):
    return analyze_meeting(notes)
