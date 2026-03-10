import json
import os
import re

def normalize_text(text):
    if not text:
        return ""
    #  Remove timestamps and speaker labels (e.g., [00:01:23], [Speaker 1])
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'\[.*?\]|\(.*?\)', '', text)   
    fillers = [r'\bHello everyone\b',r'\buhm\b', r'\buh\b', r'\bactually\b', 
               r'\byou know\b', r'\blike\b', r'\bso\b', 
               r'\bwell\b', r'\bI mean\b', r'\bkind of\b', 
               r'\bsort of\b', r'\bhello\b', r'\bhi\b', 
               r'\byeah\b',r'\bhello everyone\b', r'\bmm\b', 
               r'\bhmm\b', r'\ber\b', r'\bem\b',r'\bwe\b',
               r'\bjust\b', r'\bvery\b', r'\breally\b',
               r'\bgot\b', r'\bokay\b', r'\bokay\b', r'\bso\b', r'\bwell\b', r'\bI mean\b',r'\blarge language models from scratch series\b' 
               ,r'\bLLMs from scratch series\b',
                 r'\bLLM from scratch series\b',
                   r'\bLLM from scratch\b',r'\bwelcome\b',r'\blecture\b', 
                   r'\bLLMs from scratch\b',r'\btoday\b',r'\bToday\b', 
                   r'\blarge language models from scratch\b']
    for filler in fillers:
        text = re.sub(filler, '', text, flags=re.IGNORECASE)
    text = text.replace('..', '.').replace('!!', '!').replace('??', '?')   
    return text

def run_normalization(corpus_dir="raw_corpus"):  
    if not os.path.exists(corpus_dir):
        print(f"[X] Error: Folder '{corpus_dir}' not found!")
        return
    for filename in os.listdir(corpus_dir):
        if filename.endswith(".json"):
            file_path = os.path.join(corpus_dir, filename)
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            raw_text = data.get('fulltext_refined', "")
            
            if not raw_text:
                print(f" [!] Skipping {filename}: No text to normalize.")
                continue
                
            clean_text = normalize_text(raw_text)            
            data['fulltext_normalized'] = clean_text           
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)            
            print(f" [✓] Normalized: {data['metadata'].get('title', filename)}")

# if __name__ == "__main__":
#     run_normalization()