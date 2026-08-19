import json

from services.google_ai_service import client, MODEL


class LLMRecommendationService:

    @staticmethod
    def generate(
        input_data,
        prediction,
        supplier_recommendations=None
    ):
        """
        Generate grounded AI recommendations.

        Gemini must only use facts provided in the input.
        It must not invent infrastructure, policies,
        prices, government programs, or other facts.
        """

        if supplier_recommendations is None:
            supplier_recommendations = []

        # -----------------------------------------
        # Format supplier information
        # -----------------------------------------

        if supplier_recommendations:

            supplier_text = "\n".join(
                [
                    (
                        f"- {supplier.get('state', 'Unknown')}: "
                        f"supplier score "
                        f"{supplier.get('supplier_score', 'N/A')}, "
                        f"production "
                        f"{supplier.get('production', 'N/A')}, "
                        f"market arrivals "
                        f"{supplier.get('market_arrivals', 'N/A')}, "
                        f"shortage risk "
                        f"{supplier.get('shortage_risk', 'N/A')}, "
                        f"market pressure "
                        f"{supplier.get('market_pressure', 'N/A')}"
                    )
                    for supplier in supplier_recommendations
                ]
            )

        else:

            supplier_text = (
                "No supplier recommendations were generated."
            )

        # -----------------------------------------
        # Prompt
        # -----------------------------------------

        prompt = f"""
You are an Agricultural Supply Chain Risk Analyst.

Analyze the commodity shortage prediction using ONLY
the information explicitly provided below.

IMPORTANT GROUNDING RULES:

1. Do NOT invent facts.
2. Do NOT assume infrastructure exists.
3. Do NOT assume government policies exist.
4. Do NOT assume MSP values unless explicitly provided.
5. Do NOT assume irrigation systems, warehouses,
   transportation networks, subsidies, imports,
   government schemes, or other external facts.
6. If a fact is not provided, do not present it as a fact.
7. Recommendations must be based on the supplied data.
8. Clearly distinguish between observed data and suggested actions.
9. Supplier states listed below are recommendations from
   the supplier-ranking system. Do not claim that a supplier
   has confirmed available stock.
10. Do not create numerical values that are not provided.

INPUT DATA

Crop:
{input_data["Crop"]}

State:
{input_data["State"]}

Year:
{input_data["Year"]}

Crop Area:
{input_data["Crop_Area"]}

Crop Production:
{input_data["Crop_Production"]}

Crop Yield:
{input_data["Crop_Yield"]}

Market Arrival Quantity:
{input_data["Total_Arrival_Quantity"]}

Average Modal Price:
{input_data["Average_Modal_Price"]}

Population:
{input_data["Population"]}

Disaster Count:
{input_data["Disaster_Count"]}

Total Deaths:
{input_data["Total_Deaths"]}

Total Affected:
{input_data["Total_Affected"]}

Total Damage USD:
{input_data["Total_Damage_USD"]}

Production Growth:
{input_data["Production_Growth"]}

Price Growth:
{input_data["Price_Growth"]}

Arrival Growth:
{input_data["Arrival_Growth"]}

Predicted Shortage Probability:
{prediction:.4f}

Predicted Shortage Risk Percentage:
{prediction * 100:.2f}%

POTENTIAL SUPPLIER STATES:

{supplier_text}


TASK

Provide a concise supply-chain risk analysis.

Your response must contain:

- summary:
  Explain the predicted risk using only supplied information.

- main_reasons:
  Exactly 3 reasons based on the supplied data.

- recommendations:
  Exactly 4 practical actions that could reduce or monitor
  the identified risk.

- government_actions:
  Exactly 3 possible policy/administrative actions.
  These must be written as proposed actions, not as claims
  that the government is already doing them.

If supplier recommendations are available, mention them
only as potential supplier states.

Return ONLY valid JSON in exactly this format:

{{
    "summary": "",
    "main_reasons": [
        "",
        "",
        ""
    ],
    "recommendations": [
        "",
        "",
        "",
        ""
    ],
    "government_actions": [
        "",
        "",
        ""
    ]
}}
"""

        # -----------------------------------------
        # Gemini request
        # -----------------------------------------

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        text = response.text.strip()

        # -----------------------------------------
        # Remove markdown code fences
        # -----------------------------------------

        if text.startswith("```"):

            text = (
                text
                .replace("```json", "")
                .replace("```", "")
                .strip()
            )

        # -----------------------------------------
        # Parse JSON
        # -----------------------------------------

        return json.loads(text)