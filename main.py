from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from anthropic import Anthropic

load_dotenv()

app = FastAPI()

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SECRET = "test"


class SolveRequest(BaseModel):
    question: str
    options: list[str]
    secret: str


class SolveResponse(BaseModel):
    question: str
    options: list[str]
    predicted_answer: str


@app.post("/solve", response_model=SolveResponse)
async def solve(req: SolveRequest):

    if req.secret != SECRET:
        return {"question": req.question,
                "options": req.options,
                "predicted_answer": "Invalid secret key"}

    prompt = f"""
    Question: {req.question}
    Options: {req.options}
    Choose the correct option and reply with ONLY the answer text.
    """

    try:
        response = client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=50,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        answer = response.content[0].text.strip()

    except Exception as e:
        answer = f"Error: {str(e)}"

    return {
        "question": req.question,
        "options": req.options,
        "predicted_answer": answer
    }
