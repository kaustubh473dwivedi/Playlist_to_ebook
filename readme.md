# Lecture-to-Book Pipeline
Kaustubh Dwivedi
**Source:** [YouTube Playlist](https://www.youtube.com/playlist?list=PLPTV0NXA_ZSgsLAr8YCgCwhPIJNNtexWu)

---

## Quick Start
1. `conda install -c conda-forge ffmpeg` — required for transcript generation
2. Install the requirements
3. Start Ollama by running `ollama_serve.ipynb` in Colab
4. Paste the tunnel link into `call_llm` function
5. Run `main.py` — this will articulate and run everything

---

## Flow of Execution
```
i)   ASR
ii)  Cleaning of the transcript
iii) Clustering of similar topics and controlled merging
iv)  LLM reduction into high technical density chunks and then chapters
v)   Merging and bookification
```

---------------------------------------------------------------

## i) ASR
```
Playlist metadata
      ↓
yt-dlp download (or reuse existing file)
      ↓
Find audio file
      ↓
Faster-Whisper transcription (GPU)
      ↓
Save JSON
      ↓
Delete audio
```

## ii) Transcript Cleaning
A cleaning pass is implemented over the transcript. Filler words, timestamps and unnecessary signs are removed. Filler words can unnecessarily increase the corpus and affect the distance/similarity calculation between two chunks.

## iii)

we do agglomerative clustering  after breaking the whole transcript into chunks of sentences . we have a chunk along with its metadata  and its source . 
Encoding the chunks  from 768 dimensional space to 100 dimensional space via PCA .because we want to remove dimension that can generate noise and wrong similarity.

a total of 2616 chunks are formed .
Clustering is done in two phases to avoid eneven clustering .It was observed that in clustering  biggest cluster is extremely bigger than the next bigger cluster .
so we do a clustering based on cosine distance using furthest distence linkage and  with conservative clusters .
results -> 129 clusters with average chunks percluster about 70 and max being 98 .

and then further reduction on number of clusters  to 35 by choosing two nearest cluster based on centroid distance and penalty on thier size otherwise the one cluster will again start accumulating .
<!-- Threshold: 0.4 | Resulting Clusters: 676
Threshold: 0.5 | Resulting Clusters: 306
Threshold: 0.6 | Resulting Clusters: 131
Threshold: 0.7 | Resulting Clusters: 53
Threshold: 0.8 | Resulting Clusters: 21 -->

**Phase 1 results:** 129 clusters, average chunks per cluster ~70, max 98.

**Phase 2:** Further reduction to 35 clusters by choosing two nearest clusters based on centroid distance with a penalty on their size — otherwise one cluster will again start accumulating.

## iv) LLM Reduction
Each cluster is converted into a book chapter that is highly dense in technical aspects and low on hallucinations.
- **Step 1** — Reduction of chunks of sentences into high-density sections
- **Step 2** — Combining high-density sections and passing into LLM for chapter generation

## v) Bookification
Table of contents is generated and the final book is assembled.

---------------------------------------------------------------

Use of model ->I used the llama3.1 7b maodel with context length of 128k tokens which is required for  big transcripts .Other wise a significant portion of content will be lost as context length will burst with smaller model.

We use local inference via Ollama as there is no rate limit and we can expose it for inference with google colab using the compute of google .

---------------------------------------------------------------









## Ollama on Google Colab
Local GPUs cannot fully load a 7B model. Colab's **Tesla T4 (15GB VRAM)** runs the same model.

### 1. Install Ollama
```python
!apt-get install -y zstd pciutils lshw -q
!curl -fsSL https://ollama.com/install.sh | sh
```
`pciutils`/`lshw` enable GPU auto-detection.

### 2. Start the Server
```python
import subprocess, time
subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(5)
!curl -s http://localhost:11434  # → "Ollama is running"
```

### 3. Pull a Model
```python
!ollama pull llama3.1  # 128k context — handles large document pipelines
```

### 4. Expose via Cloudflare Tunnel
Colab is isolated. A public tunnel is needed to reach it locally.
```python
import subprocess, time, re
!wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O cloudflared
!chmod +x cloudflared
tunnel = subprocess.Popen(["./cloudflared", "tunnel", "--url", "http://localhost:11434"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(5)
for line in tunnel.stdout:
    line = line.decode()
    if "trycloudflare.com" in line:
        url = re.search(r'https://\S+\.trycloudflare\.com', line)
        if url: print(f"URL: {url.group()}"); break
```

### 5. Call from Local Machine
```python
requests.post(f"{OLLAMA_URL}/api/generate",
    json={"model": "llama3.1", "prompt": prompt, "stream": False},
    headers={"Content-Type": "application/json",
             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
    timeout=120)
```

### Verify
```python
!nvidia-smi  # GPU-Util → 90%
```

Paste the tunnel link into `call_llm` function in `map_reduction_and_llm_summarisation.py`.

---------------------------------------------------------------

possible error that cabe shown 

[X] Error calling LLM: ('Connection aborted.', ConnectionResetError(10054, 'An existing connection was forcibly closed by the remote host', None, 10054, None))