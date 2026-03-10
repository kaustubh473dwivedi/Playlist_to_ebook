#kaustubh dwivedi
import whisper
import os
import json
import subprocess
# from faster_whisper import WhisperModel
# from concurrent.futures import ThreadPoolExecutor, as_completed
# model = WhisperModel("tiny", device="cpu", compute_type="int8")
model = whisper.load_model("tiny",device = "cuda") 
def process_video(v, output_dir, temp_dir):
    v_id, v_title = v['id'], v['title']
    v_file = os.path.join(output_dir, f"{v_id}.json")

    if os.path.exists(v_file):
        print(f"[!] Already have {v_id}, skipping...")
        return

    print(f"\n[*] Processing: {v_title}")
    # temp_audio_path = os.path.join(temp_dir, f"{v_id}.webm")

    print(f"    [+] Downloading audio stream...")
    dl_cmd = [
    'yt-dlp',
    '-f', 'ba',              # Best audio
    '--extract-audio',
    '--audio-format', 'mp3',
    '--audio-quality', '0',  # Highest quality
    '--extractor-args', 'youtube:player_client=default',
    '--no-playlist',
    '-o', os.path.join(temp_dir, f"{v_id}.%(ext)s"), # Use variable extension
    f"https://www.youtube.com/watch?v={v_id}"
]
    try:
        subprocess.run(dl_cmd, check=True)
    except subprocess.CalledProcessError:
        print(f"[X] Download failed for {v_id}")
        return
    # subprocess.run(dl_cmd,check=True) # Showing progress is helpful
    # audio_files = [
    #     os.path.join(temp_dir, f)
    #     for f in os.listdir(temp_dir)
    #     if f.startswith(v_id)
    # ]
    audio_files = [
    os.path.join(temp_dir, f)
    for f in os.listdir(temp_dir)
    if v_id in f
    ]
    
    if not audio_files:
        print(f"    [X] Failed to download audio for {v_id}")
        return

    temp_audio_path = max(audio_files, key=os.path.getctime)
    #  TRANSCRIBE
    if os.path.exists(temp_audio_path):
        print("transcribing...")
        # segments, info = model.transcribe(temp_audio_path,beam_size=1,vad_filter=True)
        # text = " ".join(segment.text for segment in segments)

        result = model.transcribe(temp_audio_path)
        text = result['text']
        #  SAVE DATA
        with open(v_file, 'w', encoding='utf-8') as f:
            json.dump({
                "metadata": {"title": v_title, "id": v_id},
                "fulltext_refined": text
            }, f, indent=2, ensure_ascii=False)
        
        #  CLEANUP (Delete audio to save disk space)
        os.remove(temp_audio_path)
        print(f"    [✓] Saved to {v_file}")
    else:
        print(f"    [X] Failed to download audio for {v_id}")




def stage_1(playlist_url, output_dir="raw_corpus", workers=1):
    os.makedirs(output_dir, exist_ok=True)
    temp_dir = "temp_audio"
    os.makedirs(temp_dir, exist_ok=True)
  
    print(f"[*] Mining playlist metadata: {playlist_url}")
    cmd = ['yt-dlp', '--flat-playlist', '--dump-single-json', playlist_url]
    res = subprocess.run(cmd, capture_output=True, text=True)
    videos = json.loads(res.stdout)['entries']
    # with ThreadPoolExecutor(max_workers=workers) as executor:

    #     futures = [
    #         executor.submit(process_video, v, output_dir, temp_dir)
    #         for v in videos
    #     ]

    #     for f in as_completed(futures):
    #         f.result()
    for v in videos:
       process_video(v, output_dir, temp_dir)
        

# if __name__ == "__main__":
#     MY_URL = "https://www.youtube.com/playlist?list=PLPTV0NXA_ZSgsLAr8YCgCwhPIJNNtexWu"
#     stage_1(MY_URL)
#     run_normalization()