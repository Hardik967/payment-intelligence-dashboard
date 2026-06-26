import pandas as pd
import numpy as np
import os


class DataPreprocessor:

    def __init__(self, file_path):
        self.file_path = file_path

    def load_data(self):
        """
        Load Online Retail II CSV dataset
        """

        print("Loading dataset...")

        df = pd.read_csv(
            self.file_path,
            parse_dates=["InvoiceDate"],
            encoding="ISO-8859-1"
        )

        print(f"Dataset Loaded Successfully")
        print(f"Rows : {len(df):,}")
        print(f"Columns : {len(df.columns)}")

        return df

    def clean_data(self, df):

        print("\nCleaning Data...")

        df = df.copy()

        # Remove duplicates
        df.drop_duplicates(inplace=True)

        # Remove missing descriptions
        df = df[df["Description"].notna()]

        # Remove missing invoice numbers
        df = df[df["Invoice"].notna()]

        # Fill Customer IDs
        df["Customer ID"] = df["Customer ID"].fillna(0)

        # Positive prices only
        df = df[df["Price"] > 0]

        # Remove zero quantity
        df = df[df["Quantity"] != 0]

        print("Cleaning Completed")

        return df

    def feature_engineering(self, df):

        print("\nCreating Features...")

        df = df.copy()

        # ---------------------------------------
        # Revenue
        # ---------------------------------------

        df["OrderValue"] = df["Quantity"] * df["Price"]

        # ---------------------------------------
        # Refund Detection
        # ---------------------------------------

        df["RefundFlag"] = np.where(
            df["Invoice"].astype(str).str.startswith("C"),
            "Refund",
            "Completed"
        )

        # ---------------------------------------
        # Invoice Status
        # ---------------------------------------

        df["InvoiceStatus"] = np.where(
            df["RefundFlag"] == "Refund",
            "Cancelled",
            "Completed"
        )

        # ---------------------------------------
        # Refund Amount
        # ---------------------------------------

        df["RefundAmount"] = np.where(
            df["RefundFlag"] == "Refund",
            abs(df["OrderValue"]),
            0
        )

        # ---------------------------------------
        # Revenue
        # ---------------------------------------

        df["Revenue"] = np.where(
            df["RefundFlag"] == "Completed",
            df["OrderValue"],
            0
        )

        # ---------------------------------------
        # Net Revenue
        # ---------------------------------------

        df["NetRevenue"] = (
            df["Revenue"] - df["RefundAmount"]
        )

        # ---------------------------------------
        # Date Features
        # ---------------------------------------

        df["Year"] = df["InvoiceDate"].dt.year

        df["Month"] = df["InvoiceDate"].dt.strftime("%Y-%m")

        df["MonthName"] = df["InvoiceDate"].dt.month_name()

        df["Quarter"] = df["InvoiceDate"].dt.quarter

        df["Day"] = df["InvoiceDate"].dt.date

        df["Weekday"] = df["InvoiceDate"].dt.day_name()

        df["Hour"] = df["InvoiceDate"].dt.hour

        # ---------------------------------------
        # Reconciliation Status
        # ---------------------------------------

        df["ReconciliationStatus"] = np.where(
            df["NetRevenue"] >= 0,
            "Matched",
            "Mismatch"
        )

        # ---------------------------------------
        # Failure Flag
        # ---------------------------------------

        df["FailureFlag"] = np.where(
            df["InvoiceStatus"] == "Cancelled",
            "Failed",
            "Successful"
        )

        # ---------------------------------------
        # Failure Reason
        # ---------------------------------------

        df["FailureReason"] = np.where(
            df["FailureFlag"] == "Failed",
            "Cancelled Order",
            "Successful Payment"
        )

        print("Feature Engineering Completed")

        return df

    def save_data(self, df):

        print("\nSaving Processed Dataset...")

        output_path = "data/processed_data.csv"

        os.makedirs("data", exist_ok=True)

        df.to_csv(
            output_path,
            index=False
        )

        print(f"Saved Successfully -> {output_path}")

    def process(self):

        df = self.load_data()

        df = self.clean_data(df)

        df = self.feature_engineering(df)

        self.save_data(df)

        return df


if __name__ == "__main__":

    processor = DataPreprocessor(
        "data/online_retail_II.csv"
    )

    processed_df = processor.process()

    print("\n-------------------------------------")
    print("Processing Completed Successfully")
    print("-------------------------------------")

    print(processed_df.head())

    print("\nFinal Dataset Shape :", processed_df.shape)

    print("\nColumns Created:")

    for column in processed_df.columns:
        print(column)