from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
import google.generativeai as genai
import fitz
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3-flash-preview")

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("index.html", encoding="utf-8") as f:
        return f.read()

@app.post("/roast")
async def roast_resume(file: UploadFile = File(...)):
    pdf_bytes = await file.read()
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()

    prompt = f"""You are a brutally honest, witty career coach.

First, roast this resume like a comedy roast — be specific, savage, and funny about every weak point. Use emojis. Be harsh but not mean-spirited.
 Do not use any markdown formatting like ** or * for bold or italic. Plain text only.

Then, under a clear heading "✅ FIXED VERSION", rewrite the entire resume properly, fixing every issue you just mocked.

Here is the resume:

{text}"""

    response = model.generate_content(prompt)
    return {"result": response.text}