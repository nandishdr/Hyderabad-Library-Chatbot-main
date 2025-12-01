# langchain_helper.py
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

from secret_key import groq_api_key, serpapi_key

# ✅ Correct SerpAPI client import
from serpapi import GoogleSearch

import os


# Optional: set env var for Groq
os.environ["GROQ_API_KEY"] = groq_api_key

# Initialize Groq LLM
llm = ChatGroq(
    temperature=0.4,  # a bit controlled, so answers are clear
    groq_api_key=groq_api_key,
    model="llama-3.1-8b-instant",
)

parser = StrOutputParser()


def get_libraries_from_serpapi(user_text: str, city: str = "Hyderabad"):
    """
    Use SerpAPI (Google Maps engine) to get a list of REAL
    libraries and study places in Hyderabad based on user_text.

    user_text can be:
    - "Madhapur"
    - "Libraries in KPHB"
    - "Study places near Gachibowli"
    We just pass it into the Google Maps query.
    """

    if not serpapi_key:
        print("⚠️ serpapi_key is missing in secret_key.py")
        return []

    try:
        # We search for libraries / study rooms / study cafes.
        params = {
            "engine": "google_maps",
            "q": f"library OR study room OR study cafe in {user_text}, {city}",
            "type": "search",
            "api_key": serpapi_key,
        }

        search = GoogleSearch(params)
        results = search.get_dict()

        local_results = results.get("local_results", [])
        if not local_results:
            print("No local_results from SerpAPI")
            return []

        places = []
        for r in local_results:
            title = (r.get("title") or "").strip()
            address = (r.get("address") or "").strip()
            rating = r.get("rating")
            reviews = r.get("reviews")
            open_state = r.get("hours") or r.get("open_state")

            if title:
                places.append(
                    {
                        "name": title,
                        "address": address,
                        "rating": rating,
                        "reviews": reviews,
                        "open_state": open_state,
                    }
                )

        print(f"[DEBUG] SerpAPI found {len(places)} places")
        return places

    except Exception as e:
        print("Error calling SerpAPI:", e)
        return []


def format_places_markdown(places):
    """
    Turn the list of places into a markdown string.
    """
    if not places:
        return "I couldn't find any libraries or study spaces for that area. Try a nearby location or a simpler area name."

    lines = []
    for idx, p in enumerate(places, start=1):
        line = f"**{idx}. {p['name']}**\n"
        if p.get("address"):
            line += f"   - 📍 Address: {p['address']}\n"
        if p.get("rating"):
            line += f"   - ⭐ Rating: {p['rating']} "
            if p.get("reviews"):
                line += f"({p['reviews']} reviews)\n"
            else:
                line += "\n"
        if p.get("open_state"):
            line += f"   - 🕒 Status: {p['open_state']}\n"
        lines.append(line)

    return "\n".join(lines)


def generate_chatbot_answer(user_text: str):
    """
    1. Call SerpAPI to get real places.
    2. Format a markdown list.
    3. Optionally ask LLM to add a small intro/summary using LangChain.
    """

    places = get_libraries_from_serpapi(user_text=user_text, city="Hyderabad")
    places_md = format_places_markdown(places)

    # If nothing found, just return the plain message
    if not places:
        return places_md

    # Use LLM to create a friendly intro + short guidance
    prompt = PromptTemplate(
        input_variables=["user_text", "places_md"],
        template=(
            "You are a helpful Hyderabad study-space assistant.\n"
            "The user asked: {user_text}\n\n"
            "Below is a list of real libraries and study places (in markdown):\n"
            "{places_md}\n\n"
            "Write a short friendly reply for the user:\n"
            "- 1–2 lines of summary\n"
            "- Then show the list AS-IS after a heading 'Here are some options:'\n"
            "- Do not invent extra places.\n"
        ),
    )

    answer = (prompt | llm | parser).invoke(
        {"user_text": user_text, "places_md": places_md}
    )

    return answer.strip()


if __name__ == "__main__":
    # Simple test (run: python langchain_helper.py)
    query = "libraries in Madhapur"
    print(generate_chatbot_answer(query))
