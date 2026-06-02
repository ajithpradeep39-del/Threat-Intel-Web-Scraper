# scraper.py

import requests
import pandas as pd
import json
import logging
from bs4 import BeautifulSoup
from datetime import datetime
from config import *

# Logging Setup
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

all_articles = []


def scrape_hackernews():
    url = "https://thehackernews.com/"

    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        articles = soup.find_all("div", class_="body-post")

        count = 0

        for article in articles:

            if count >= MAX_ARTICLES_PER_SOURCE:
                break

            title_tag = article.find(
                "h2",
                class_="home-title"
            )

            if not title_tag:
                continue

            title = title_tag.text.strip()

            link_tag = article.find("a")

            if link_tag:
                link = link_tag.get("href")
            else:
                link = "N/A"

            date_tag = article.find(
                "span",
                class_="h-datetime"
            )

            if date_tag:
                pub_date = date_tag.text.strip()
            else:
                pub_date = "Unknown"

            all_articles.append({
                "Title": title,
                "Source": "The Hacker News",
                "Date": pub_date,
                "Link": link,
                "Collected": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            })

            count += 1

        logging.info(
            f"Hacker News: {count} articles collected"
        )

    except Exception as e:

        logging.error(
            f"Hacker News Scraping Error: {str(e)}"
        )

        print(
            "Error scraping Hacker News:",
            e
        )


def scrape_securityweek():

    url = "https://www.securityweek.com/"

    try:

        response = requests.get(
            url,
            timeout=10
        )

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        headlines = soup.find_all("h3")

        count = 0

        for item in headlines:

            if count >= MAX_ARTICLES_PER_SOURCE:
                break

            a_tag = item.find("a")

            if not a_tag:
                continue

            title = a_tag.text.strip()

            link = a_tag.get("href")

            all_articles.append({
                "Title": title,
                "Source": "SecurityWeek",
                "Date": "Latest",
                "Link": link,
                "Collected": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            })

            count += 1

        logging.info(
            f"SecurityWeek: {count} articles collected"
        )

    except Exception as e:

        logging.error(
            f"SecurityWeek Scraping Error: {str(e)}"
        )

        print(
            "Error scraping SecurityWeek:",
            e
        )


def save_csv():

    df = pd.DataFrame(all_articles)

    df.to_csv(
        CSV_FILE,
        index=False
    )

    logging.info(
        f"CSV saved -> {CSV_FILE}"
    )


def save_json():

    with open(
        JSON_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_articles,
            file,
            indent=4
        )

    logging.info(
        f"JSON saved -> {JSON_FILE}"
    )


def run_scraper():

    logging.info(
        "Threat collection started"
    )

    all_articles.clear()

    scrape_hackernews()
    scrape_securityweek()

    save_csv()
    save_json()

    logging.info(
        f"Total Articles Collected: {len(all_articles)}"
    )

    print(
        f"Collected {len(all_articles)} articles"
    )


if __name__ == "__main__":
    run_scraper()