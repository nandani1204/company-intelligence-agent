
import json
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL


client = Groq(api_key=GROQ_API_KEY)


def extract_founders(company_name, search_results):

    if not search_results:
        return []

    search_text = "\n\n".join(
        [
            f"Title: {item.get('title', '')}\n"
            f"Snippet: {item.get('snippet', '')}\n"
            f"Source: {item.get('source_url', '')}"
            for item in search_results
        ]
    )

    prompt = f"""
    You are a company research analyst.

    Company: {company_name}

    Search results:
    {search_text}

    Extract founders and co-founders mentioned in the evidence.

    Rules:
    1. Do not invent names.
    2. Include only people explicitly identified as founders,
       co-founders, or company founders in the evidence.
    3. Do not assume that every CEO is a founder.
    4. Do not treat unrelated people as founders.
    5. Return an empty list if no reliable evidence exists.
    6. Include the source URL supporting each person.

    Return JSON in this exact structure:

    {{
        "founders": [
            {{
                "name": "Person name",
                "role": "Founder or Co-Founder",
                "evidence": "Short supporting statement",
                "source_url": "Source URL"
            }}
        ]
    }}
    """

    try:

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Extract factual founder information. Never invent people."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0
        )

        result = response.choices[0].message.content

        if not result:
            return []

        parsed = json.loads(result)

        return parsed.get("founders", [])

    except Exception as error:

        print(f"Founder extraction error: {error}")
        return []
