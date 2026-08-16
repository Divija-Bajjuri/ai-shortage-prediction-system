from services.supplier_recommendation_service import (
    SupplierRecommendationService
)


service = SupplierRecommendationService()


result = service.recommend_suppliers(
    crop="Rice",
    shortage_state="Punjab",
    top_n=3
)


print("\n========================================")
print("SUPPLIER RECOMMENDATIONS")
print("========================================")

if not result:
    print("No suitable supplier states found.")

else:

    for index, supplier in enumerate(result, start=1):

        print(f"\nRank {index}")

        print(
            f"State              : "
            f"{supplier['state']}"
        )

        print(
            f"Supplier Score     : "
            f"{supplier['supplier_score']}"
        )

        print(
            f"Production         : "
            f"{supplier['production']}"
        )

        print(
            f"Market Arrivals    : "
            f"{supplier['market_arrivals']}"
        )

        print(
            f"Shortage Risk      : "
            f"{supplier['shortage_risk']}"
        )

        print(
            f"Market Pressure    : "
            f"{supplier['market_pressure']}"
        )