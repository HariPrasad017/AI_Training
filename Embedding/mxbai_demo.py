
import ollama
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import time

# 1. Select embedding model
model_name = "mxbai-embed-large"

# 2. Prepare sentences
text1 = "Artificial Intelligence is transforming the world."
text2 = "AI is changing how people live and work."

# 3. Generate first embedding
print("Generating first embedding...")
start = time.time()

response1 = ollama.embed(
    model=model_name,
    input=text1
)

embedding1 = response1["embeddings"][0]

# 4. Generate second embedding
response2 = ollama.embed(
    model=model_name,
    input=text2
)

embedding2 = response2["embeddings"][0]

end = time.time()

# 5. Display embedding information
print("\nModel:", model_name)
print("Embedding Shape:", np.array(embedding1).shape)
print("Number of values:", len(embedding1))

print("\nFirst 10 embedding values:")
print(embedding1[:10])

# 6. Calculate cosine similarity
similarity = cosine_similarity(
    [embedding1],
    [embedding2]
)

print("\nCosine Similarity:", similarity[0][0])

# 7. Execution time
print("\nExecution Time:", round(end - start, 3), "seconds")
