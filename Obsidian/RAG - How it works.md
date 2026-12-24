> [!abstract] In one line RAG finds the passages that match a question and gives them to an LLM, so it answers from ==my documents== instead of only from its training.

## The pipeline

Every questionOnce per PDFPDFsPagesChunksVectorsFAISS indexQuestionQuestion vectorClosest chunksLLMAnswer + page numbers

## Key terms

|Term|Meaning|
|---|---|
|Chunk|A short piece of a page, small enough to search and to fit in the prompt|
|Embedding|A list of numbers that represents the meaning of a text|
|Vector index|Finds the stored vectors closest to the question's vector|
|Reranking|A second, slower check that reorders the best results|
|Fine-tuning|Training an existing model further on my own data|

## How "closest" is measured

Cosine similarity compares the direction of two vectors. A higher score means a closer meaning.

sim(q,c)=q⋅c∥q∥∥c∥sim(q,c)=∥q∥∥c∥q⋅c​

## RAG or fine-tuning?

- **RAG** adds facts. A new PDF only needs indexing, not training.
- **Fine-tuning the LLM** mostly changes style and behaviour.
- **Fine-tuning the embedding model** can improve search. This is the training part of my project.

> [!warning] Wrong answers are often search errors If the right chunk isn't found, the LLM can't use it. Check the retrieved chunks before blaming the LLM.

## Project parts

- [ ] 1. [[RAG Part 1 - Reading PDFs|Read PDFs]]
- [ ] 2. Chunking
- [ ] 3. Embeddings
- [ ] 4. FAISS index and search
- [ ] 5. Local LLM with Ollama
- [ ] 6. Full RAG with page citations
- [ ] 7. Evaluation
- [ ] 8. Train the embedding model
- [ ] 9. Reranking and keyword search
- [ ] 10. Chat interface and README