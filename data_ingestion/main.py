#Kaustubh Dwivedi  Date - 4 th march

MY_URL = "https://www.youtube.com/playlist?list=PLPTV0NXA_ZSgsLAr8YCgCwhPIJNNtexWu"
import os
from flask import json
from ASR import stage_1
from cleaning_pass import run_normalization
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
#################################################
stage_1(MY_URL,workers=1)
run_normalization()
print("Stages 1 completed")

#################################################
from clustering import stage_2_clustering
stage_2_clustering()
print("clustering  done.")
###################################################
# stage 3 : map-reduce and LLM bookification
from map_reduction_and_llm_summarisation import process_cluster_1
output_folder = "chapters"
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

with open("final_ordered_outline.json", "r") as f:
    clusters = json.load(f)

for cluster_id, data in clusters.items():
    file_path = os.path.join(output_folder, f"{cluster_id}_chapter.md")
    
    if os.path.exists(file_path):
        print(f"[SKIP] {cluster_id} already exists, skipping...")
        continue

    print("go")
    cluster_text = "\n\n".join([item['content'] for item in data])
    print(f"cluster id : {cluster_id}")
    # print(f"cluster text : {cluster_text[:500]}..")
  
    final_text = process_cluster_1(cluster_text,cluster_id)
    
    with open(file_path, "w", encoding='utf-8') as f:
        f.write(final_text)

############################################################
print("stage 3 done")
from merging import assemble_book, md_to_pdf
if not os.path.exists("chapters"):
        print(" run the previous stages ")
else:
        assemble_book()
##############################################################

md_to_pdf("Textbook.md", "Textbook.pdf")
print(" stage 4 done ")
##########################################################3