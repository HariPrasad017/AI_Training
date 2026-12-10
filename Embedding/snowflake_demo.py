import ollama
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import time

model_name = "snowflake-arctic-embed"

text1 = "Artificial Intelligence is transforming the world."
text2 = "AI is changing how people live and work."

print("Generating embeddings using Snowflake Arctic Embed...")

start = time.time()

response1 = ollama.embed(model=model_name, input=text1)
embedding1 = response1["embeddings"][0]

response2 = ollama.embed(model=model_name, input=text2)
embedding2 = response2["embeddings"][0]

end = time.time()

similarity = cosine_similarity([embedding1], [embedding2])

print("\nModel:", model_name)
print("Embedding Shape:", np.array(embedding1).shape)
print("Number of values:", len(embedding1))

print("\nFirst 10 embedding values:")
print(embedding1[:10])

print("\nCosine Similarity:", similarity[0][0])
print("Execution Time:", round(end - start, 3), "seconds")