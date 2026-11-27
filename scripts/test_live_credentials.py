import asyncio
import httpx
from backend.app.core.config import settings

async def test_structured():
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent?key={settings.GEMINI_API_KEY}"
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": "Generate a JSON object with keys: business_name (string), verdict (string PROCEED or STOP), score (number 0-100). Output raw JSON only."}]
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 200,
            "responseMimeType": "application/json"
        }
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        res = await client.post(url, json=payload)
        print("Status:", res.status_code)
        if res.status_code == 200:
            print("Output:", res.json()["candidates"][0]["content"]["parts"][0]["text"])
        else:
            print("Error:", res.text)

if __name__ == "__main__":
    asyncio.run(test_structured())
