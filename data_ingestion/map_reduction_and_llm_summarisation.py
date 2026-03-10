from concurrent.futures import ThreadPoolExecutor
import json
import os
import requests
import sys
sys.stdout.reconfigure(encoding='utf-8')
# ///////////////////////////////////////////
# def call_lllm(prompt, temperature=0.3):
#     payload = {
#         "model": "llama3",  
#         "prompt": prompt,
#         "stream": False,
#         "options": {"temperature": temperature}
#     }
#     response = requests.post("http://localhost:11434/api/generate", json=payload)
#     return response.json()['response']

# //////////////////////////////////////
# def call_lllm(prompt, temperature=0.3,top_p=0.9):

#     payload = {
#         "model": "mistral",   #  llama3
#         "prompt": prompt,
#         "stream": False,
#         "options": {"temperature": temperature,"top_p":top_p, "seed": 42}
#     }
#     try:

#         response = requests.post(
#             "http://localhost:11434/api/generate",
#             json=payload
#         )
#         return response.json()['response']

#     except Exception as e:
#         print(f"[X] Error calling LLM: {e}")
#     return ""


# /////////////////////////////////////////////////////
OLLAMA_URL = "https://prevention-dans-discretion-wishlist.trycloudflare.com"  # paste your ngrok URL here

def call_llm(prompt, temperature=0.4, top_p=0.9):
    payload = {
        "model": "llama3.1",
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature, "top_p": top_p, "seed": 56}
    }
    try:
        response = requests.post(
            "https://prevention-dans-discretion-wishlist.trycloudflare.com/api/generate",
            json=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            },
            timeout=120  
        )
        print(f"Status: {response.status_code}")  # add this to debug
        return response.json()['response']

    except Exception as e:
        print(f"[X] Error calling LLM: {e}")
    return ""

# ///////////////////////////////////////////////

# import os
# from dotenv import load_dotenv
# from google import genai
# load_dotenv()
# api_key = os.getenv("GEMINI_API_KEY")
# client = genai.Client(api_key=api_key)

# def call_llm_google(prompt, temperature=0.3):

#     response = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=prompt
#     )
#     return response.text
# /////////////////////////////////////////////
def get_chunks(text, chunk_size=5000):
    """Splits text into chunks of defined length."""
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

# def process_cluster(cluster_content):
#     chunks = get_chunks(cluster_content)
#     print(f"[*] Mapping {len(chunks)} chunks...")
    
#     summarized_chunks = []
#     for chunk in chunks:
#         map_prompt = f"Summarize the following technical text for a textbook chapter:\n{chunk}"
#         summary = call_llm(map_prompt, temperature=0.3)
#         print(f"length of summary : {len(summary)}")
#         # time.sleep(12) 
#         summarized_chunks.append(summary)
#     combined_summaries = "\n\n".join(summarized_chunks)
#     reduce_prompt = f"Take these technical summaries and combine them into one professional, cohesive textbook chapter:\n{combined_summaries}"
    
#     final_chapter = call_llm(reduce_prompt, temperature=0.2)
#     return final_chapter



def process_cluster_1(cluster_content,cluster_id):

    chunks = get_chunks(cluster_content)
    print(f"[*] Mapping {len(chunks)} chunks...")
    
    def summarize_chunk(chunk):
        l = len(chunk)/12
        print(l)
        map_prompt = f"""Reduce and summarise  the following  transcript segment into a 
           formal,extremely  high-density section . 
            your chunk starts from here-> ::\n{chunk}\n 
            **end of chunk** **instruction**Make it  clear, 
            and professional. 
            use third person perspective.do not add unnecessary
            information out of the original text."""
        
        summary = call_llm(map_prompt, temperature=0.3,top_p=0.9)
        print(f"length of summary : {len(summary)}")
        return summary


    summarized_chunks = []

    with ThreadPoolExecutor(max_workers=1) as executor:
        summarized_chunks = list(executor.map(summarize_chunk, chunks))
    
    combined_summaries = "\n\n".join(summarized_chunks)
    reduce_prompt = f"""
    you are  text book writer and this is **chapter number {cluster_id}** .Convert following drafted sections into one cohesive, textbook chapter.
    Add clear logical structure, but keep  technical depth intact. Use professional language suitable for a textbook.
    Ensure  paragraph at  end of one section leads logically into the next.
    Logical Hierarchy should be maintained .Structure  chapter using proper Markdown levels (## for Main Topics, ### for Sub-topics).
    Do not add anything that is not in the original text. **Do not remove any technical details**. 
    **Do not add examples or analogies that are not in the original text**.**remember it is not summarisation task ** .assume you are are a book chapter writer .
    **drafted section starts ** -> {combined_summaries} **END of drafted section** .**Give the chapter  a good heading as well**. 
    """
    final_chapter = call_llm(reduce_prompt, temperature=0.4,top_p=0.8)
    return final_chapter



# ///////////////////////////////////////////////////
# output_folder = "chapters"
# if not os.path.exists(output_folder):
#     os.makedirs(output_folder)

# with open("final_book_outline.json", "r") as f:
#     clusters = json.load(f)

# for cluster_id, data in clusters.items():
#     cluster_text = "\n\n".join([item['content'] for item in data])
#     print(f"cluster id : {cluster_id}")
#     # print(f"cluster text : {cluster_text[:500]}..")

#     final_text = process_cluster_1(cluster_text)
#     file_path = os.path.join(output_folder, f"{cluster_id}_chapter.md")
#     with open(file_path, "w", encoding='utf-8') as f:
#         f.write(final_text)
    