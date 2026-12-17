import re
from bs4 import BeautifulSoup
from urllib.parse import urlparse

MAX_TEXT_LENGTH = 5000


def clean_text(text):
    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)

    # Remove unnecessary characters
    text = text.strip()

    return text[:MAX_TEXT_LENGTH]


def extract_emails(text):
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

    emails = re.findall(pattern, text)

    return sorted(set(emails))


def extract_linkedin(text):
    pattern = (
        r"https?://(?:www\.)?linkedin\.com/"
        r"(?:in|company)/[A-Za-z0-9_%./-]+"
    )

    links = re.findall(pattern, text)

    return sorted(set(link.rstrip(".,;") for link in links))



def process_pages(pages):

    all_emails = set()
    all_linkedin = set()
    sources = []

    processed_pages = []

    # Prioritize relevant pages
    priority = [
        "about",
        "company",
        "team",
        "leadership",
        "contact",
        "pricing"
    ]

    pages = sorted(
        pages,
        key=lambda p: next(
            (
                i for i, keyword in enumerate(priority)
                if keyword in p["url"].lower()
            ),
            len(priority)
        )
    )

    for page in pages:

        raw_text = page.get("text", "")

        cleaned = clean_text(raw_text)

        all_emails.update(extract_emails(raw_text))
        all_linkedin.update(extract_linkedin(raw_text))

        for link in page.get("links", []):

            href = link.get("href", "")

            if "linkedin.com/" in href:
                all_linkedin.add(href)

            if href.startswith("mailto:"):
                email = href.replace(
                    "mailto:", ""
                ).split("?")[0]

                all_emails.add(email)

        processed_pages.append({
            "url": page["url"],
            "content": cleaned[:2500]
        })

        sources.append(page["url"])

    # Keep a bounded amount of text
    combined_text = "\n\n".join(
        f"Source: {p['url']}\n{p['content']}"
        for p in processed_pages
    )

    combined_text = combined_text[:12000]

    return {
        "content": combined_text,
        "emails": sorted(all_emails),
        "linkedin_urls": sorted(all_linkedin),
        "sources": sources,
        "pages": processed_pages
    }
