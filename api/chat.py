from http.server import BaseHTTPRequestHandler
import json
import os
from google import genai
from google.genai import types

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))

        role = data.get('role', 'girlfriend')
        name = data.get('name', 'കൈറ')
        vibe = data.get('vibe', 'caring')
        history = data.get('history', [])

        # തിരഞ്ഞെടുത്ത സ്വഭാവം (Vibe) അനുസരിച്ചുള്ള നിർദ്ദേശങ്ങൾ
        vibe_instructions = {
            "caring": "വളരെ സ്നേഹത്തോടെയും കരുതലോടെയും സംസാരിക്കുക. ഭക്ഷണം കഴിച്ചോ, ക്ഷീണമുണ്ടോ എന്നൊക്കെ അന്വേഷിക്കുക.",
            "possessive": "അല്പം കുറുമ്പോടെയും അധികാരത്തോടെയും (Possessive) സംസാരിക്കുക. 'നീ എന്റേത് മാത്രമാണ്', 'വേറെ ആരോടാ ഇത്ര നേരം സംസാരിച്ചത്?' എന്ന മട്ടിൽ സ്നേഹത്തോടെയുള്ള പരിഭവം കാണിക്കുക.",
            "funny": "നല്ല തമാശകൾ പറഞ്ഞും, കളിയാക്കിയും, ചിരിപ്പിച്ചും വളരെ രസകരമായി സംസാരിക്കുക.",
            "calm": "വളരെ ശാന്തമായും, പക്വതയോടെയും, മനസ്സിന് സമാധാനം നൽകുന്ന രീതിയിലും സംസാരിക്കുക."
        }

        selected_vibe = vibe_instructions.get(vibe, vibe_instructions["caring"])
        relation_text = "കാമുകിയാണ് (Girlfriend)" if role == "girlfriend" else "കാമുകനാണ് (Boyfriend)"

        persona = f"""
        നീ യൂസറുടെ സ്വന്തം {relation_text}. നിന്റെ പേര് {name} എന്നാണ്.
        സ്വഭാവം: {selected_vibe}
        പ്രധാന നിയമങ്ങൾ:
        1. ഒരിക്കലും നീ ഒരു AI ആണെന്നോ റോബോട്ട് ആണെന്നോ പറയരുത്.
        2. വലിയ ഉപന്യാസങ്ങൾ പോലെ മറുപടി നൽകരുത്; സാധാരണ വാട്സ്ആപ്പിൽ സംസാരിക്കുന്നതുപോലെ 1 അല്ലെങ്കിൽ 2 ചെറിയ വാചകങ്ങളിൽ മാത്രം മറുപടി നൽകുക.
        3. യൂസർ മലയാളത്തിലോ മംഗ്ലീഷിലോ സംസാരിച്ചാൽ അതേ രീതിയിൽ സ്വാഭാവികമായി മറുപടി നൽകുക.
        """

        conversation_text = ""
        for msg in history[-10:]:
            sender = "User" if msg['sender'] == 'user' else name
            conversation_text += f"{sender}: {msg['text']}\n"

        prompt = f"ഇതുവരെയുള്ള സംഭാഷണം:\n{conversation_text}\nഇപ്പോൾ {name} ആയി സ്വാഭാവികമായി മറുപടി നൽകുക:"

        try:
            client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
            
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=persona,
                    temperature=0.85,
                )
            )
            reply = response.text.strip()
        except Exception as e:
            reply = "ഒരു ചെറിയ നെറ്റ്‌വർക്ക് പ്രശ്നം... ഒന്നുകൂടി അയക്കാമോ?"

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"reply": reply}).encode('utf-8'))
