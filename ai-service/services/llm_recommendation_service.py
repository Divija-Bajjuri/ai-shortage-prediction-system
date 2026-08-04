import json
from services.google_ai_service import client, MODEL


class LLMRecommendationService:

    @staticmethod
    def generate(input_data, prediction):

        prompt = f"""
You are an Agricultural Supply Chain Expert.

Analyze the following prediction.

Crop:
{input_data["Crop"]}

State:
{input_data["State"]}

Season:
{input_data["Season"]}

Crop Production:
{input_data["Crop_Production"]}

Crop Yield:
{input_data["Crop_Yield"]}

Rainfall:
{input_data["Avg_rainfall"]}

Population:
{input_data["Population"]}

Market Price:
{input_data["Average_Modal_Price"]}

News Risk:
{input_data["News_Risk"]}

Disaster Score:
{input_data["Disaster_Score"]}

Predicted Shortage Risk:
{prediction:.2f}

Return ONLY valid JSON.

{{
    "summary":"",
    "main_reasons":[
        "",
        "",
        ""
    ],
    "recommendations":[
        "",
        "",
        "",
        ""
    ],
    "government_actions":[
        "",
        "",
        ""
    ]
}}
"""

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        text = response.text.strip()

        if text.startswith("```"):
            text = (
                text.replace("```json", "")
                .replace("```", "")
                .strip()
            )

        return json.loads(text)