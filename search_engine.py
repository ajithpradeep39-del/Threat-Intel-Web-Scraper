# search_engine.py

import pandas as pd
from config import *

def search_articles(keyword):

    df = pd.read_csv(CSV_FILE)

    results = df[
        df["Title"].str.contains(
            keyword,
            case=False,
            na=False
        )
    ]

    if results.empty:
        print("\nNo matching articles found.\n")
    else:
        print("\nMatching Articles:\n")
        print(results[["Title", "Source"]])

    return results


def filter_source(source):

    df = pd.read_csv(CSV_FILE)

    results = df[
        df["Source"].str.lower() == source.lower()
    ]

    if results.empty:
        print("\nNo articles found.\n")
    else:
        print(results)

    return results


if __name__ == "__main__":

    print("\nThreat Intelligence Search Engine")
    print("-" * 40)

    keyword = input(
        "Enter keyword: "
    )

    search_articles(keyword)