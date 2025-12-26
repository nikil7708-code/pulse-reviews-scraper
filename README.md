# SaaS Review Scraper (Pulse Assignment)
This project scrapes SaaS product reviews from public review websites and stores them in JSON format.
It supports command-line arguments for:
- company name
- start date
- end date
- review source
The scraped reviews are saved into `reviews_output.json`.
---

## 🚀 How to Run
### 1️⃣ (Optional) Create and activate virtual environment

```bash
python -m venv venv
.\venv\Scripts\activate

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt

### 3️⃣ Run the scraper

```bash
python scraper.py --company "<company>" --start_date YYYY-MM-DD --end_date YYYY-MM-DD --source <source>

### Example

```bash
python scraper.py --company "zoom" --start_date 2024-01-01 --end_date 2024-12-31 --source trustpilot


---

## 🗂 Supported Review Sources

| Source     | Status               | Notes                               |
|------------|----------------------|-------------------------------------|
| Trustpilot | ✅ Stable            | Main source used for scraping demo  |
| G2         | ⚠️ Sometimes blocked | Some pages block automated scrapers |
| Capterra   | ⚠️ Experimental      | Layout changes frequently           |

> If a site blocks scraping, Trustpilot is used as a reliable fallback.


---

## 📄 Output Format (JSON)

Output is saved to:



Each review is stored like this:

```json
{
  "title": "No title",
  "review": "...",
  "date": "2025-12-16T19:45:11.000Z",
  "rating": "unknown",
  "source": "Trustpilot"
}


---

## 📝 Notes / Assumptions

- Some websites block automated scrapers, which is expected.
- Trustpilot is used to reliably demonstrate scraping logic.
- Date filtering is applied where possible.
- Project is for learning and assignment use only.


---

## 📦 Sample Output

A sample file is included:


You can open it to see example scraped reviews without running the script.
