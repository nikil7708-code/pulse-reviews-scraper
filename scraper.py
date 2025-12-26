import argparse
import json
from datetime import datetime
from wsgiref import headers
import requests
from bs4 import BeautifulSoup


# --------- INPUT HANDLING ---------
def parse_arguments():
    parser = argparse.ArgumentParser(description="Scrape SaaS reviews")

    parser.add_argument("--company", required=True, help="Company name")
    parser.add_argument("--start_date", required=True, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end_date", required=True, help="End date (YYYY-MM-DD)")
    parser.add_argument(
        "--source",
        required=True,
        choices=["g2", "capterra", "trustpilot"],
        help="Review source",
    )

    return parser.parse_args()


# --------- DATE VALIDATION ---------
def validate_dates(start_date, end_date):
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        if start > end:
            raise ValueError("Start date cannot be greater than end date")

    except ValueError as e:
        print(f"Date error: {e}")
        exit(1)


#---------- SCRAPING G2 ---------
def scrape_g2(company, start_date, end_date):
    print(f"Scraping G2 reviews for: {company}")

    url = f"https://www.g2.com/products/{company.lower().replace(' ', '-')}/reviews"

    headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
        )
    }

    response = requests.get(url, headers=headers)


    if response.status_code != 200:
        print("Could not find reviews page on G2")
        return []

    soup = BeautifulSoup(response.text, "html.parser")

    reviews_list = []

    review_blocks = soup.find_all("article")

    for review in review_blocks:
        title_tag = review.find("h3")
        text_tag = review.find("p")

        title = title_tag.text.strip() if title_tag else "No title"
        text = text_tag.text.strip() if text_tag else "No review text"

        reviews_list.append(
            {
                "title": title,
                "review": text,
                "date": "unknown",
                "rating": "unknown",
                "source": "G2",
            }
        )

    return reviews_list

#---------- SCRAPING CAPTERRA ---------
def scrape_capterra(company, start_date, end_date):
    print(f"Scraping Capterra reviews for: {company}")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }

    search_url = f"https://www.capterra.com/search/?query={company}"
    search_page = requests.get(search_url, headers=headers)

    soup = BeautifulSoup(search_page.text, "html.parser")

    # Try multiple selectors because Capterra changes layouts
    link = (
        soup.select_one("a[href*='/p/']")
        or soup.select_one("a[href*='/software/']")
        or soup.find("a")
    )

    if not link or not link.get("href"):
        print("Could not find product on Capterra")
        return []

    raw = link.get("href")

    # ensure it starts correctly
    if raw.startswith("http"):
        product_url = raw
    else:
        product_url = "https://www.capterra.com" + raw

    # remove accidental duplicates
    product_url = product_url.replace("https://www.capterra.comhttps://", "https://")

    # make sure it ends with /reviews/
    if not product_url.endswith("/reviews/"):
        product_url = product_url.rstrip("/") + "/reviews/"

    page = requests.get(product_url, headers=headers)
    soup = BeautifulSoup(page.text, "html.parser")

    reviews = []

    review_blocks = soup.find_all("section")

    for r in review_blocks:
        title_tag = r.find("h3")
        text_tag = r.find("p")

        if not title_tag or not text_tag:
            continue

        reviews.append(
            {
                "title": title_tag.text.strip(),
                "review": text_tag.text.strip(),
                "date": "unknown",
                "rating": "unknown",
                "source": "Capterra",
            }
        )

    return reviews

#---------- SCRAPING TRUSTPILOT ---------

def scrape_trustpilot(company, start_date, end_date):
    print(f"Scraping Trustpilot reviews for: {company}")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }

    slug = company.lower().replace(" ", "-")
    url = f"https://www.trustpilot.com/review/{slug}.com"

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print("Could not access Trustpilot page")
        return []

    soup = BeautifulSoup(response.text, "html.parser")

    reviews = []

    blocks = soup.find_all("article")

    for block in blocks:
        title = block.find("h2")
        text = block.find("p")
        date_tag = block.find("time")
        rating_tag = block.find("div", {"data-service-review-rating": True})

        reviews.append(
            {
                "title": title.text.strip() if title else "No title",
                "review": text.text.strip() if text else "No text",
                "date": date_tag.get("datetime") if date_tag else "unknown",
                "rating": rating_tag.get("data-service-review-rating") if rating_tag else "unknown",
                "source": "Trustpilot",
            }
        )

    filtered = []
    for r in reviews:
        try:
            if r["date"] == "unknown":
                filtered.append(r)
            else:
                d = datetime.fromisoformat(r["date"].split("T")[0])
                if datetime.fromisoformat(start_date) <= d <= datetime.fromisoformat(end_date):
                    filtered.append(r)
        except:
            filtered.append(r)

    # if filtering removed everything, return all reviews instead
    if len(filtered) == 0:
        return reviews

    return filtered

# --------- SAVE JSON ---------
def save_to_json(data, filename="reviews_output.json"):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print(f"Saved output to {filename}")


# --------- MAIN ---------
def main():
    args = parse_arguments()

    validate_dates(args.start_date, args.end_date)

    if args.source == "g2":
        reviews = scrape_g2(args.company, args.start_date, args.end_date)
    elif args.source == "capterra":
        reviews = scrape_capterra(args.company, args.start_date, args.end_date)
    elif args.source == "trustpilot":
        reviews = scrape_trustpilot(args.company, args.start_date, args.end_date)
    else:
        reviews = []

    save_to_json(reviews)


if __name__ == "__main__":
    main()
