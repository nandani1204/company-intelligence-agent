import asyncio
import json
import os

from crawler import crawl_company
from extractor import process_pages
from llm_processor import generate_intelligence
from linkedin_finder import find_founder_profiles


COMPANIES = [
    "postman.com",
    "supabase.com",
    "vapi.ai"
]


async def process_company(domain):

    print("\n" + "=" * 60)
    print(f"Processing company: {domain}")
    print("=" * 60)

    try:

        # STEP 1: Crawl website
        pages = await crawl_company(domain)

        if not pages:
            print(f"No content retrieved for {domain}")

            return {
                "company_domain": domain,
                "status": "failed",
                "error": "No website content retrieved"
            }

        # STEP 2: Extract and clean content
        extracted_data = process_pages(pages)

        if not extracted_data["content"].strip():
            return {
                "company_domain": domain,
                "status": "failed",
                "error": "No usable text extracted"
            }

        # STEP 3: LLM intelligence extraction
        intelligence = generate_intelligence(
            domain,
            extracted_data
        )

        # Check whether LLM extraction succeeded
        if intelligence is None:
            return {
                "company_domain": domain,
                "status": "failed",
                "error": "LLM extraction failed",
                "sources": extracted_data["sources"]
            }

        # STEP 4: Find missing founder LinkedIn profiles
        print(f"\nSearching LinkedIn profiles for {domain}...")

        try:
            candidates = find_founder_profiles(
                domain,
                intelligence.get("leadership", [])
            )

            intelligence["linkedin_candidates"] = candidates["linkedin_profiles"]
            intelligence["founder_discovery"] = candidates["founder_discovery"]

            print(
                f"Found {len(candidates)} LinkedIn candidate(s) "
                f"for {domain}"
            )

        except Exception as search_error:
            print(f"LinkedIn search failed: {search_error}")

            intelligence["linkedin_candidates"] = []

        # STEP 5: Add extraction status
        intelligence["status"] = "success"

        print(f"\nCompleted: {domain}")

        return intelligence

    except Exception as e:

        print(f"Unexpected error for {domain}: {e}")

        return {
            "company_domain": domain,
            "status": "failed",
            "error": str(e)
        }


async def main():

    results = []

    for domain in COMPANIES:

        result = await process_company(domain)

        results.append(result)

    # Create output directory
    os.makedirs("output", exist_ok=True)

    # Save JSON report
    output_file = "output/company_intelligence.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Final summary
    print("\n" + "=" * 60)
    print("COMPANY INTELLIGENCE PIPELINE COMPLETED")
    print("=" * 60)

    print(f"Companies processed: {len(results)}")

    print(
        f"Successful: "
        f"{sum(r.get('status') == 'success' for r in results)}"
    )

    print(
        f"Failed: "
        f"{sum(r.get('status') == 'failed' for r in results)}"
    )

    print(f"\nReport saved at: {output_file}")


if __name__ == "__main__":

    asyncio.run(main())
