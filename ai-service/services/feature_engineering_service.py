import pandas as pd
import numpy as np


class FeatureEngineeringService:

    @staticmethod
    def calculate_production_growth(df):
        """
        Calculates year-over-year production growth safely.
        """

        df = df.sort_values(["State", "Crop", "Year"])

        df["Production_Growth"] = (
            df.groupby(["State", "Crop"])["Crop_Production"]
            .pct_change()
        )

        # Replace infinity with NaN
        df["Production_Growth"] = df["Production_Growth"].replace(
            [np.inf, -np.inf],
            np.nan
        )

        # Replace NaN with 0
        df["Production_Growth"] = (
            df["Production_Growth"]
            .fillna(0)
        )

        return df

    @staticmethod
    def calculate_price_growth(df):
        """
        Calculates year-over-year price growth safely.
        """

        df = df.sort_values(["State", "Crop", "Year"])

        df["Price_Growth"] = (
            df.groupby(["State", "Crop"])["Average_Modal_Price"]
            .pct_change()
        )

        # Replace infinity with NaN
        df["Price_Growth"] = df["Price_Growth"].replace(
            [np.inf, -np.inf],
            np.nan
        )

        # Replace NaN with 0
        df["Price_Growth"] = (
            df["Price_Growth"]
            .fillna(0)
        )

        return df

    @staticmethod
    def calculate_rainfall_anomaly(df):
        """
        Difference from state's average rainfall.
        """

        state_avg = (
            df.groupby("State")["Avg_rainfall"]
            .transform("mean")
        )

        df["Rainfall_Anomaly"] = (
            df["Avg_rainfall"] - state_avg
        )

        return df

    @staticmethod
    def calculate_disaster_score(df):
        """
        Calculates a weighted disaster score.
        """

        if "Total_Deaths" not in df.columns:
            return df

        if "Total_Affected" not in df.columns:
            return df

        if "Total_Damage_USD" not in df.columns:
            return df

        df["Disaster_Score"] = (
            df["Total_Deaths"].fillna(0) * 0.4
            + df["Total_Affected"].fillna(0) * 0.00001
            + df["Total_Damage_USD"].fillna(0) * 0.000001
        )

        return df

    @staticmethod
    def calculate_supply_score(df):
        """
        Higher production and arrivals indicate better supply.
        """

        df["Supply_Score"] = (
            df["Crop_Production"].fillna(0)
            - df["Total_Arrival_Quantity"].fillna(0) / 1000
        )

        return df

    @staticmethod
    def calculate_market_pressure(df):
        """
        Higher prices with lower production indicate market pressure.
        """

        df["Market_Pressure"] = (
            df["Average_Modal_Price"].fillna(0)
            /
            df["Crop_Production"].replace(0, 1)
        )

        return df

    @staticmethod
    def calculate_shortage_risk(df):
        """
        Creates the target variable for ML.
        """

        df["Shortage_Risk"] = (
            0.30 * df["Market_Pressure"].fillna(0)
            + 0.25 * df["Disaster_Score"].fillna(0)
            + 0.20 * df["News_Risk"].fillna(0)
            - 0.15 * df["Supply_Score"].fillna(0)
            - 0.10 * df["Production_Growth"].fillna(0)
        )

        return df