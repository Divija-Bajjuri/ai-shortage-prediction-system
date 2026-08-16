import pandas as pd


class SupplierRecommendationService:

    def __init__(self):
        self.data_path = "datasets/final_ml_features.csv"
        self.df = pd.read_csv(self.data_path)

    def recommend_suppliers(
        self,
        crop,
        shortage_state,
        top_n=3
    ):
        """
        Recommend states that can potentially supply a commodity
        when the target state faces shortage.

        Ranking is based on:
        - Low shortage risk
        - High production
        - High market arrivals
        - Lower market pressure
        """

        # Work on a copy of the dataset
        df = self.df.copy()

        # -----------------------------------------
        # 1. Filter by commodity
        # -----------------------------------------

        df = df[
            df["Crop"].astype(str).str.lower() == crop.lower()
        ].copy()

        # -----------------------------------------
        # 2. Remove shortage state
        # -----------------------------------------

        df = df[
            df["State"].astype(str).str.lower()
            != shortage_state.lower()
        ].copy()

        if df.empty:
            return []

        # -----------------------------------------
        # 3. Convert numerical columns safely
        # -----------------------------------------

        numerical_columns = [
            "Shortage_Risk",
            "Crop_Production",
            "Total_Arrival_Quantity",
            "Market_Pressure"
        ]

        for column in numerical_columns:

            if column in df.columns:

                df.loc[:, column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                ).fillna(0)

        # -----------------------------------------
        # 4. Prefer Total season when available
        # -----------------------------------------

        total_season = df[
            df["Season"].astype(str).str.lower() == "total"
        ].copy()

        if not total_season.empty:
            df = total_season

        # Make sure df is always a separate copy
        df = df.copy()

        # -----------------------------------------
        # 5. Keep states with acceptable risk
        # -----------------------------------------

        df = df[
            df["Shortage_Risk"] < 60
        ].copy()

        if df.empty:
            return []

        # -----------------------------------------
        # 6. Normalization function
        # -----------------------------------------

        def normalize(series):

            min_value = series.min()
            max_value = series.max()

            # If every value is the same
            if max_value == min_value:

                return pd.Series(
                    1.0,
                    index=series.index
                )

            return (
                (series - min_value)
                /
                (max_value - min_value)
            )

        # -----------------------------------------
        # 7. Calculate individual scores
        # -----------------------------------------

        df.loc[:, "production_score"] = normalize(
            df["Crop_Production"]
        )

        df.loc[:, "arrival_score"] = normalize(
            df["Total_Arrival_Quantity"]
        )

        # Lower shortage risk = better supplier
        df.loc[:, "risk_score"] = (
            1 - normalize(
                df["Shortage_Risk"]
            )
        )

        # Lower market pressure = better supplier
        df.loc[:, "pressure_score"] = (
            1 - normalize(
                df["Market_Pressure"]
            )
        )

        # -----------------------------------------
        # 8. Calculate overall supplier score
        # -----------------------------------------

        df.loc[:, "Supplier_Score"] = (

            df["production_score"] * 0.35

            +

            df["arrival_score"] * 0.25

            +

            df["risk_score"] * 0.25

            +

            df["pressure_score"] * 0.15
        )

        # -----------------------------------------
        # 9. Sort suppliers by score
        # -----------------------------------------

        df = df.sort_values(
            "Supplier_Score",
            ascending=False
        )

        # -----------------------------------------
        # 10. Generate recommendations
        # -----------------------------------------

        recommendations = []

        for _, row in df.head(top_n).iterrows():

            recommendations.append({

                "state": row["State"],

                "crop": row["Crop"],

                "supplier_score": round(
                    float(row["Supplier_Score"]) * 100,
                    2
                ),

                "production": round(
                    float(row["Crop_Production"]),
                    2
                ),

                "market_arrivals": round(
                    float(row["Total_Arrival_Quantity"]),
                    2
                ),

                "shortage_risk": round(
                    float(row["Shortage_Risk"]),
                    2
                ),

                "market_pressure": round(
                    float(row["Market_Pressure"]),
                    2
                )
            })

        return recommendations