# report_generator.py

import pandas as pd
from datetime import datetime
from config import *

def generate_report():

    try:
        df = pd.read_csv(CSV_FILE)

        total_articles = len(df)

        source_counts = df["Source"].value_counts()

        report = []

        report.append("=" * 60)
        report.append("THREAT INTELLIGENCE REPORT")
        report.append("=" * 60)

        report.append(
            f"\nGenerated: {datetime.now()}"
        )

        report.append(
            f"\nTotal Articles Collected: {total_articles}"
        )

        report.append("\nArticles By Source:")

        for source, count in source_counts.items():

            report.append(
                f"  {source}: {count}"
            )

        report.append("\nRecent Intelligence:")

        for _, row in df.head(10).iterrows():

            report.append(
                f"\nTitle: {row['Title']}"
            )

            report.append(
                f"Source: {row['Source']}"
            )

            report.append(
                f"Date: {row['Date']}"
            )

            report.append(
                f"Link: {row['Link']}"
            )

        with open(REPORT_FILE, "w", encoding="utf-8") as file:

            file.write("\n".join(report))

        print("Report generated successfully")

    except Exception as e:

        print("Error:", e)


if __name__ == "__main__":
    generate_report()