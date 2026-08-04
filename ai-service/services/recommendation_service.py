class RecommendationService:

    @staticmethod
    def generate(result: dict):

        risk = result["predicted_shortage_risk"]
        level = result["risk_level"]

        recommendations = []

        if level == "Low":

            recommendations.extend([
                "Production levels are healthy.",
                "No emergency procurement required.",
                "Continue monitoring rainfall.",
                "Maintain current warehouse stock.",
                "Monitor market prices weekly."
            ])

        elif level == "Medium":

            recommendations.extend([
                "Increase monitoring of crop production.",
                "Prepare reserve stock for essential commodities.",
                "Monitor weather forecasts closely.",
                "Coordinate with local suppliers.",
                "Review transportation logistics."
            ])

        else:

            recommendations.extend([
                "Issue an early shortage warning.",
                "Increase procurement immediately.",
                "Release buffer stock.",
                "Increase imports from nearby states.",
                "Monitor prices every day.",
                "Coordinate with disaster management authorities.",
                "Prepare emergency distribution plans."
            ])

        result["recommendations"] = recommendations

        return result