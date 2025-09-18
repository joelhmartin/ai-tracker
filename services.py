import os
import uuid
from datetime import datetime
import openai
from models import Prompt, Brand, MentionLog
from app import db

client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def query_openai(prompt_text: str) -> str:
    """
    Sends a prompt to the OpenAI API and returns the response.
    """
    if not client.api_key:
        print("Error: OPENAI_API_KEY environment variable not set.")
        return "Error: OPENAI_API_KEY not configured."

    try:
        # Using gpt-4o-mini for speed and cost-effectiveness as requested
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt_text}]
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error querying OpenAI: {e}")
        return f"Error: Could not get response from OpenAI. Details: {e}"

def run_all_prompts():
    """
    Runs all active prompts, checks for brand mentions, and logs the results.
    """
    print("Starting prompt run...")
    prompts = Prompt.query.filter_by(is_active=True).all()
    brands = Brand.query.all()

    if not prompts or not brands:
        print("No active prompts or brands to run. Skipping.")
        return

    run_id = str(uuid.uuid4())
    run_timestamp = datetime.utcnow()

    for prompt in prompts:
        response_text = query_openai(prompt.text)
        for brand in brands:
            is_mentioned = brand.name.lower() in response_text.lower()
            log_entry = MentionLog(
                run_id=run_id, prompt_id=prompt.id, brand_id=brand.id,
                response_text=response_text, mentioned=is_mentioned, timestamp=run_timestamp
            )
            db.session.add(log_entry)
    db.session.commit()
    print(f"Finished run {run_id} for {len(prompts)} prompts.")