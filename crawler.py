import asyncio
from urllib.parse import urljoin, urlparse, urldefrag
from playwright.async_api import async_playwright

MAX_PAGES = 8
TIMEOUT = 30000

RELEVANT_KEYWORDS = [
    "about",
    "team",
    "company",
    "contact",
    "pricing",
    "leadership",
    "founder",
    "management",
    "careers"
]

COMMON_PATHS = [
    "/about",
    "/about-us",
    "/company",
    "/team",
    "/leadership",
    "/contact",
    "/pricing"
]


def normalize_domain(domain):
    if not domain.startswith(("http://", "https://")):
        domain = "https://" + domain

    return domain.rstrip("/")


def is_same_domain(url, domain):
    return urlparse(url).netloc.lower() == urlparse(domain).netloc.lower()


def is_relevant(url):
    path = urlparse(url).path.lower()
    return any(keyword in path for keyword in RELEVANT_KEYWORDS)


async def scrape_page(page, url):
    try:
        response = await page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=TIMEOUT
        )

        if response and response.status >= 400:
            print(f"HTTP {response.status}: {url}")
            return None

        # Allow JavaScript content to render
        try:
            await page.wait_for_load_state(
                "networkidle",
                timeout=8000
            )
        except Exception:
            pass

        # Remove unnecessary HTML elements
        await page.evaluate("""
            () => {
                document.querySelectorAll(
                    'script, style, svg, noscript, iframe, nav, footer'
                ).forEach(el => el.remove());
            }
        """)

        text = await page.locator("body").inner_text(
            timeout=5000
        )

        links = await page.locator("a[href]").evaluate_all("""
            elements => elements.map(a => ({
                href: a.href,
                text: a.innerText.trim()
            }))
        """)

        return {
            "url": url,
            "text": text,
            "links": links
        }

    except Exception as e:
        print(f"Failed to scrape {url}: {e}")
        return None


async def crawl_company(domain):
    domain = normalize_domain(domain)

    print(f"\nCrawling: {domain}")

    results = []
    visited = set()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
            )
        )

        page = await context.new_page()

        homepage = await scrape_page(page, domain)

        if not homepage:
            await browser.close()
            return results

        results.append(homepage)
        visited.add(domain)

        candidates = []

        # Discover links from the homepage
        for link in homepage["links"]:
            url = urldefrag(link["href"])[0]

            if (
                url
                and is_same_domain(url, domain)
                and is_relevant(url)
                and url not in visited
            ):
                candidates.append(url)

        # Also try common company pages
        for path in COMMON_PATHS:
            candidates.append(urljoin(domain + "/", path.lstrip("/")))

        # Remove duplicates while preserving order
        candidates = list(dict.fromkeys(candidates))

        # Visit relevant pages
        for url in candidates:
            if len(results) >= MAX_PAGES:
                break

            if url in visited:
                continue

            visited.add(url)

            data = await scrape_page(page, url)

            if data and data["text"].strip():
                results.append(data)
                print(f"Successfully scraped: {url}")

        await browser.close()

    print(f"Pages collected: {len(results)}")

    return results
