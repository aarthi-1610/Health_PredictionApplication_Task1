from groq import Groq
import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

def predict_health_risk(glucose, haemoglobin, cholesterol):

    prompt = f"""
    Patient Values:

    Glucose = {glucose}
    Haemoglobin = {haemoglobin}
    Cholesterol = {cholesterol}

    Return ONLY ONE LINE.

    Format:

    Low Risk - Healthy blood test values.

    OR

    Medium Risk - Slightly elevated cholesterol.

    OR

    High Risk - High glucose and cholesterol levels.
    """

    try:
        response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)

        return response.choices[0].message.content

    except Exception as e:
     return f"Error: {str(e)}"