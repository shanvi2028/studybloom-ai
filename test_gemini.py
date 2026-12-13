
import tomllib
import requests

with open(".streamlit/secrets.toml", "rb") as f:
    secrets = tomllib.load(f)

api_key = secrets["GEMINI_API_KEY"]

url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"

headers = {
    "Content-Type": "application/json",
    "x-goog-api-key": api_key
}

payload = {
    "contents": [
        {
            "parts": [
                {"text": "Reply with only: Gemini is working."}
            ]
        }
    ]
}

print("Sending request using requests...")

try:
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=(15, 30)
    )

    print("HTTP Status:", response.status_code)
    print("Response:")
    print(response.text[:1500])

except requests.exceptions.RequestException as e:
    print("Request failed:", repr(e))
