import numpy as np
import json
import os
from sentence_transformers import SentenceTransformer
from sklearn.cluster import AgglomerativeClustering
from sklearn.decomposition import PCA
# The process of tokenization and embedding.
# {Distance} = 1 - {Similarity}

def stage_2_clustering(corpus_dir="raw_corpus"):
    
    print("[*] Loading the Librarian (AI Model)...")
    model = SentenceTransformer('all-mpnet-base-v2') 


    all_chunks = []
    chunk_metadata = []
    print("[*] Reading your cleaned files...")
    for filename in os.listdir(corpus_dir):
        if filename.endswith(".json"):
            with open(os.path.join(corpus_dir, filename), 'r', encoding='utf-8') as f:
                data = json.load(f)
                text = data.get('fulltext_normalized', "")
                sentences = text.split('. ')
                for i in range(0, len(sentences), 5):
                    block = ". ".join(sentences[i:i+5])
                    all_chunks.append(block)
                    chunk_metadata.append(data['metadata']['title'])

    print(f"[*] Analyzing {len(all_chunks)} blocks of text...")

    embeddings = model.encode(all_chunks, show_progress_bar=True)
    
    pca = PCA(n_components=90) 
    reduced_embeddings = pca.fit_transform(embeddings)
    reduced_embeddings = reduced_embeddings / (np.linalg.norm(reduced_embeddings, axis=1, keepdims=True) + 1e-10)

    # import numpy as np 
    # Test a range of thresholds
    # for t in [0.4, 0.5, 0.6, 0.7, 0.8]:
    #     test_model = AgglomerativeClustering(n_clusters=None, distance_threshold=t, metric='cosine', linkage='average')
    #     labels = test_model.fit_predict(embeddings)
    #     print(f"Threshold: {t} | Resulting Clusters: {len(np.unique(labels))}")

    cluster_model = AgglomerativeClustering(n_clusters=None, distance_threshold=1, metric='cosine', linkage='complete')
    cluster_labels = cluster_model.fit_predict(reduced_embeddings)
    

    # --- Controlled Merging i am doing, reason is explained in readme ---
    target_chapters = 35  
    current_labels = cluster_labels.copy()
    unique_labels = np.unique(current_labels)
    print(f"[*] Starting controlled merge from {len(unique_labels)} to {target_chapters}...")
    while len(np.unique(current_labels)) > target_chapters:
        unique_labels = np.unique(current_labels)
        centroids = [] 
        # Calculate centroids for current clusters
        for label in unique_labels:
            mask = (current_labels == label)
            centroids.append(reduced_embeddings[mask].mean(axis=0))
        
        centroids = np.array(centroids)
        norms = np.linalg.norm(centroids, axis=1, keepdims=True) + 1e-10
        centroids = centroids / norms

        #  Find the two most similar centroids (Cosine Similarity)
        sim_matrix = np.dot(centroids, centroids.T)

        # Calculate Sizes
        sizes = np.array([np.sum(current_labels == label) for label in unique_labels])
        
        # Penalty: We divide similarity by (size_i + size_j) ^ alpha
        alpha = 0.42 
        size_sum = sizes[:, None] + sizes[None, :]
        penalty = (1.0 / (size_sum + 1e-10)) ** alpha
        sim_matrix = sim_matrix * penalty

        np.fill_diagonal(sim_matrix, -np.inf) 
        
        idx1, idx2 = np.unravel_index(sim_matrix.argmax(), sim_matrix.shape)
        
        label_to_keep = unique_labels[idx1]
        label_to_remove = unique_labels[idx2]
        current_labels[current_labels == label_to_remove] = label_to_keep
    cluster_labels = current_labels


    unique_labels, counts = np.unique(cluster_labels, return_counts=True)
    cluster_sizes = dict(zip(unique_labels, counts))
    print("Cluster sizes:", cluster_sizes)
    counts = list(cluster_sizes.values())
    print(f"Total Clusters: {len(counts)}")
    print(f"Average items per chapter: {np.mean(counts):.2f}")
    print(f"Median items per chapter: {np.median(counts):.2f}")
    print(f"Chapters with < 10 items (likely noise): {len([c for c in counts if c < 10])}")
    print(f"Maximum cluster size: {max(counts)}") # Add this line

    book_outline = {}
    all_unique_labels = np.unique(cluster_labels)
    
    for label in all_unique_labels:
        # Get all indices belonging to this cluster
        indices = np.where(cluster_labels == label)[0]
        if len(indices) >= 5:
            label_str = f"Chapter_{label}"
            book_outline[label_str] = []
            
            for idx in indices:
                book_outline[label_str].append({
                    "source": chunk_metadata[idx],
                    "content": all_chunks[idx]
                })           
    print(f"[*] Filtered out tiny clusters. Final chapter count: {len(book_outline)}")

    import re

    def get_lecture_num(source):
        
        match = re.search(r'Lecture (\d+)', source)
        return int(match.group(1)) if match else 999

    def sort_key(item):
        label_str, segments = item
        lecture_ids = [get_lecture_num(s['source']) for s in segments]
        min_lecture = min(lecture_ids)
        count_at_min = lecture_ids.count(min_lecture)
        return (min_lecture, -count_at_min)

    sorted_clusters = sorted(book_outline.items(), key=sort_key)

    final_ordered_outline = {}
    for i, (old_label, segments) in enumerate(sorted_clusters):
        new_label = f"Chapter_{i+1:02d}"
        final_ordered_outline[new_label] = segments

    with open("final_ordered_outline.json", "w", encoding='utf-8') as f:
        json.dump(final_ordered_outline, f, indent=2, ensure_ascii=False)

    print(f"[✓] Done! Created {len(final_ordered_outline)} chapters in 'final_ordered_outline.json'.")

# if __name__ == "__main__":
#     stage_2_clustering()