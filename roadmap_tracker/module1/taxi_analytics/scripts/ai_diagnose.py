import os
import sys
from dotenv import load_dotenv
from groq import Groq

# Load API key from .env file
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("❌ ERROR: GROQ_API_KEY not found in .env file!")
    sys.exit(1)

client = Groq(api_key=api_key)

def diagnose_with_groq(log_content: str):
    """Send dbt error logs to Groq (Llama 3) for diagnosis."""
    
    system_prompt = """You are a Senior Data Engineer specializing in dbt and DuckDB. 
    Analyze the provided dbt test failure log. 
    Identify the failing model, explain WHY it failed, and provide the EXACT corrected SQL code.
    Format your response as:
    MODEL: <model_name>
    ISSUE: <brief explanation>
    FIX: 
    ```sql
    <corrected sql>
    ```"""

    user_prompt = f"Here is the dbt test failure log:\n\n{log_content}"

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",  # Official replacement for llama-3.1-8b-instant
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error calling Groq: {e}"

if __name__ == "__main__":
    log_file = sys.argv[1] if len(sys.argv) > 1 else "error_log.txt"
    
    print(f"🤖 Sending logs to Groq (Llama 3)...")
    
    with open(log_file, 'r') as f:
        logs = f.read()
        
    suggestion = diagnose_with_groq(logs)
    print(suggestion)
    
    #    # Save the AI's proposed fix for human review
    with open("ai_proposed_fix.md", "w", encoding="utf-8") as f:
        f.write("# AI Agent Diagnosis Report (Groq/GPT-OSS-20B)\n\n")
        f.write(suggestion)
        
    print("\n💾 Full diagnosis saved to ai_proposed_fix.md")