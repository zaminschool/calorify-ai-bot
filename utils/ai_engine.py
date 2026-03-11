import base64
import json
import re
from openai import AsyncOpenAI
from config import OPENAI_API_KEY

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def analyze_food_ai(image_path=None, text_input=None, lang="🇺🇸 English"):
    # Tizim uchun ko'rsatma (System Prompt)
    system_prompt = f"""You are a professional nutritionist AI. 
    Analyze the food and return ONLY a JSON object in {lang} language.
    Format:
    {{
      "name": "food name",
      "portion": "approx weight in grams",
      "cal": 123,
      "protein": 10,
      "fat": 5,
      "carbs": 20,
      "advice": "short healthy advice"
    }}
    Do not add any text before or after the JSON."""

    try:
        content = []
        if image_path:
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')

            content = [
                {"type": "text", "text": "Analyze this food image."},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                }
            ]
        else:
            content = [{"type": "text", "text": f"Analyze this food description: {text_input}"}]

        response = await client.chat.completions.create(
            model="gpt-4o",  # gpt-4.1 deb yozgansiz, lekin hozirgi eng yaxshisi gpt-4o
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content}
            ],
            temperature=0.2,
            max_tokens=500
        )

        result_text = response.choices[0].message.content

        # JSONni ajratib olish (Markdown kod bloklari bo'lsa ham)
        match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return None

    except Exception as e:
        print(f"AI Error: {e}")
        return None
