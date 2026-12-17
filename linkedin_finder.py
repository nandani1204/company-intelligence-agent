from ddgs import DDGS
from urllib.parse import urlparse
from founder_extractor import extract_founders


def search_web(query, max_results=5):
    """Search the web using DuckDuckGo."""

    try:
        with DDGS() as ddgs:
            return list(
                ddgs.text(query, max_results=max_results)
            )
    except Exception as error:
        print(f"Search error: {error}")
        return []


def is_linkedin_profile(url):
    try:
        parsed = urlparse(url)

        return (
            parsed.netloc.lower().endswith("linkedin.com")
            and parsed.path.lower().startswith("/in/")
        )

    except Exception:
        return False


def discover_founders(company_name):
    """Discover possible founders of a company."""

    query = f'"{company_name}" founders OR co-founders OR CEO'

    results = search_web(query, max_results=8)

    candidates = []

    for result in results:
        candidates.append({
            "title": result.get("title", ""),
            "snippet": result.get("body", ""),
            "source_url": result.get("href", ""),
            "source": "DuckDuckGo search",
            "verified": False
        })

    return candidates


def search_linkedin_profiles(person_name, company_name):
    """Find publicly indexed LinkedIn profiles."""

    query = (
        f'site:linkedin.com/in/ "{person_name}" '
        f'"{company_name}"'
    )

    results = search_web(query, max_results=5)

    candidates = []

    for result in results:
        url = result.get("href", "")

        if is_linkedin_profile(url):
            candidates.append({
                "person_name": person_name,
                "company": company_name,
                "title": result.get("title", ""),
                "linkedin_url": url,
                "snippet": result.get("body", ""),
                "source": "DuckDuckGo search",
                "verified": False
            })

    return candidates



def find_founder_profiles(company_name, leadership):

    all_candidates = []
    founder_discovery = []

    # STEP 1: Search LinkedIn for existing leadership
    for leader in leadership:

        name = leader.get("name", "").strip()
        linkedin_url = leader.get("linkedin_url", "").strip()

        if name and not linkedin_url:

            results = search_linkedin_profiles(
                name,
                company_name
            )

            all_candidates.extend(results)

    # STEP 2: Discover founders if leadership is missing
    if not leadership:

        print(f"Discovering founders for {company_name}...")

        search_results = discover_founders(company_name)

        # STEP 3: Extract founder names using Groq
        founder_discovery = extract_founders(
            company_name,
            search_results
        )

        # STEP 4: Find LinkedIn profiles for discovered founders
        for founder in founder_discovery:

            name = founder.get("name", "").strip()

            if name:

                results = search_linkedin_profiles(
                    name,
                    company_name
                )

                all_candidates.extend(results)

    return {
        "founder_discovery": founder_discovery,
        "linkedin_profiles": all_candidates
    }
