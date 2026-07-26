from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from backend.gemini_utils import summarize_text
from backend.pdf_utils import extract_text_from_pdf

app = FastAPI(
    title="AI Document Assistant",
    description="Upload a PDF and generate an AI summary.",
    version="0.1.0",
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
def home():
    return {"message": "Welcome to AI Document Assistant!"}


@app.post("/summarize")
async def summarize_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file has no filename.",
        )

    safe_filename = Path(file.filename).name
    file_path = UPLOAD_DIR / safe_filename

    try:
        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded PDF is empty.",
            )

        file_path.write_bytes(file_content)

        text = extract_text_from_pdf(file_path)

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail=(
                    "No readable text was found. "
                    "The PDF may contain scanned images."
                ),
            )

        summary = summarize_text(text)

        return {
            "message": "PDF summarized successfully",
            "filename": safe_filename,
            "characters_extracted": len(text),
            "summary": summary,
        }

    except HTTPException:
        raise

    except Exception as error:
        print(f"Summarization error: {type(error).__name__}: {error}")

        raise HTTPException(
            status_code=500,
            detail="The document could not be summarized. Check the server terminal.",
        ) from error

    finally:
        await file.close()