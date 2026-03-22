import json
from datetime import date
from google import genai
from google.genai import types
import os



api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("API key is not found in environment")
client = genai.Client(api_key=api_key) # GOOGLE_API_KEY in env

SYSTEM_PROMPT ="""
You are an Email Summarization agent

your job;
1. Summarize the email in 2-3 sentences
2. extract key points
3. extract action items (who should do what)
4. Identify deadlines
5. classify urgency: LOW, MEDIUM, or HIGH

return only valid JSON with this schema:

{
    "summary":"",
    "key_point":[],
    "action_items":[],
    "deadlines":[],
    "urgency":""
}

"""



def read_email(path="email.txt"):
    print("working")
    with open(path, "r", encoding="utf-16") as f:
        return f.read()
  
def summarize_email(email_text):
    response = client.models.generate_content(
        model ="gemini-2.5-flash",
        contents= email_text,
        config=types.GenerateContentConfig(
        system_instruction= SYSTEM_PROMPT,    
        response_mime_type="application/json",
        temperature=0.2, 
        )
    )
    return json.loads(response.text)

def save_outputs(data):
    with open("summary.json","w", encoding="utf-16") as f:
        json.dump(data,f , indent=2)
    
    with open("summary.txt", "w", encoding="utf-16") as f:
        f.write(f"Email Summary ({date.today()})\n")
        f.write("="*40 +"\n\n")
        
        f.write("Summary:\n")
        f.write(data["summary"] +"\n\n")
        
        f.write("Key Points:\n")
        for p in data.get("key_points", []):
            f.write(f"- {p}\n")
        
        
        f.write("\nAction Items:\n")
        for a in data.get("action_items", []):
            f.write(f"- {a}\n")
        
        f.write("\nDeadlines:\n")
        for d in data.get("deadlines",[]):
            f.write(f"- {d}\n")
        
        f.write(f"\nUrgency: {data.get('urgency', 'N/A')}\n")

def main():
    email_text= read_email()
    result = summarize_email(email_text)
    save_outputs(result)
    print("\nEmail summarized Successfully!")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()