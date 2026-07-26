# RAG Interview Q&A

## 1. What is RAG?

Retrieval-augmented generation retrieves relevant external evidence for a question and gives that evidence to a generator. It separates the knowledge source from model weights and makes answers more auditable.

## 2. What stages exist here?

Load Markdown -> split section documents -> embed chunks -> store vectors -> embed query -> cosine retrieval -> score/topic/evidence gate -> context-only generation -> answer plus sources or fallback.

## 3. How are documents loaded?

`MarkdownPolicyLoader` reads the configured UTF-8 file. Each `##` section becomes a LangChain `Document` with `source` and `section` metadata. The sole authority is `data/hr_policy.md`.

## 4. How are documents split?

`split_policy_documents` uses LangChain's `RecursiveCharacterTextSplitter`. It preserves document metadata as it produces chunks.

## 5. Why 450 characters and 50 overlap?

The supplied sections are short, so 450 usually preserves one complete policy statement; 50 characters protects boundary continuity if a section grows. This is a four-hour heuristic, not a benchmarked optimum.

## 6. How are embeddings generated?

Local mode uses a deterministic 384-dimensional hashing bag-of-terms embedding with small synonym expansion. OpenAI mode uses configured `OpenAIEmbeddings`. The local method is lexical and reproducible, not semantically equivalent to a production embedding model.

## 7. Where are embeddings stored?

In process, in `InMemoryVectorStore`: documents in a Python list and normalized NumPy vectors in a matrix. There is no generated or persisted index file.

## 8. How is similarity search performed?

The query is embedded and normalized, then the vector matrix is multiplied by the query vector to produce cosine scores. Positive results are sorted descending.

## 9. How many chunks are retrieved?

The configured limit defaults to three. `SimilarityPolicyRetriever` then requires a minimum score of 0.15 and retains matches within 75% of the top score. Topic gating can reduce the final set further.

## 10. How is context passed to the model?

`build_policy_messages` joins only retained chunk contents into the `{context}` slot of `POLICY_SYSTEM_PROMPT`; the original question is the human message. Tests assert the unique retrieved evidence appears in that prompt.

## 11. How are answers based on HR documents?

The generator receives only retrieved policy chunks, a no-inference instruction, and a typed `supported` contract. `PolicyAgent` rejects absent or mismatched evidence and returns the sources separately.

## 12. Can prompts eliminate hallucination?

No. Prompting, retrieval gates, structured output, and source display reduce unsupported answers but do not mathematically guarantee zero hallucination from a generative provider. Faithfulness evaluation and constrained methods are still required.

## 13. What happens when evidence is missing?

The generator is not called when no match survives. The response is: `The information is not available in the provided HR policies.` with no sources.

## 14. What happens with irrelevant retrieval?

Question topic terms are compared with candidate content. Unsupported topics such as maternity or parental leave have no supported topic evidence, so similar annual/sick chunks are discarded. A provider can also return `supported=false`.

## 15. How would retrieval precision be evaluated?

Use a labeled query set with expected relevant sections and irrelevant sections. Measure precision@k, unsupported false-positive rate, and inspect errors by wording/topic.

## 16. How would answer faithfulness be evaluated?

Compare every claim with the retrieved passages using human labels and a carefully calibrated evaluator, track citation correctness, and separately score answer relevance. Provider-based evaluation should be sampled and audited, not treated as unquestionable ground truth.

## 17. What are recall@k and precision@k?

Recall@k is the fraction of all relevant items found in the top k. Precision@k is the fraction of the top k that is relevant. With one expected section, recall@k asks whether it appeared; precision@k penalizes extra irrelevant sections.

## 18. Is a vector database necessary for three statements?

No. Direct deterministic lookup would be enough. The assignment required vector retrieval, so this implementation demonstrates it with an inspectable in-memory store instead of adding unjustified infrastructure.

## 19. Why implement vector retrieval anyway?

It proves the requested pipeline and creates a replaceable retriever boundary. The design is educational and extensible, while the documentation is honest that the current scale does not require a database.

## 20. What changes for thousands of documents?

Use asynchronous versioned ingestion, durable chunk/document metadata, a scalable vector index, hybrid semantic/keyword retrieval, reranking, metadata filters, caching, access controls, and an evaluation/monitoring pipeline.

## 21. How would metadata filtering help?

Filters can constrain by policy family, jurisdiction, employee group, language, effective date, and access scope before or during similarity search. That improves precision and prevents users retrieving policy they cannot access.

## 22. How would document versioning work?

Assign immutable document and version IDs with effective dates and approval status. Build a new index, validate it, atomically promote it, include version metadata in citations, and keep rollback/audit history.

## 23. How would access control affect retrieval?

Authorization-derived filters must run before evidence reaches the model. Index metadata should carry access scope, and cache keys, traces, and citations must not leak inaccessible chunks. Prompt instructions alone are not access control.

## 24. How would source passages be cited?

The current API returns section, source path, score, and excerpt in `PolicySource`, and the UI exposes them under supporting evidence. Production citations should add version, effective date, stable document ID, and passage offsets.

## 25. How would prompt injection in documents be handled?

Treat retrieved text as untrusted data, clearly delimit it, instruct the model not to follow embedded commands, sanitize ingestion, restrict tool access, filter suspicious content, and evaluate attack cases. Policy generation should remain tool-less; document governance and access control are primary defences.
