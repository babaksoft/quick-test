# Sample output from refactored Tutor script and prompt

## Lab input

**Model:** gpt-6-luna

**Question:** What are text embeddings, and why use cosine similarity with them?

## Beginner level

- Latency: 4190 ms
- Tokens: 119 input, 174 output, 293 total

**Intuition:** A text embedding is like a set of coordinates that captures the meaning of a piece of text. Texts with similar meanings tend to get coordinates near each other—even if they use different words.

For example, an embedding model might place “How do I reset my password?” near “I can’t log in—how do I change my password?” A **text embedding** is the list of numbers the model produces for a text.

**Cosine similarity** compares the direction of two lists of numbers. It’s useful because direction often reflects meaning, while the lists’ lengths may vary for reasons that don’t matter. A score near 1 means the embeddings point in similar directions; a score near 0 means they’re less alike.

This makes cosine similarity handy for tasks like finding relevant documents or matching a question to similar questions.

## Intermediate level

- Latency: 5446 ms
- Tokens: 131 input, 447 output, 578 total

**Text embeddings** are numerical vectors that represent the meaning or usage of text. An embedding model converts a word, sentence, or document into a list of numbers—often hundreds or thousands of dimensions—so that texts with related meanings tend to have vectors near one another.

For example, an embedding model might place “How do I reset my password?” closer to “I forgot my login credentials” than to “What’s the weather?” The vectors don’t have human-readable coordinates; their usefulness comes from how they relate to one another.

### Why cosine similarity?

Cosine similarity compares the **directions** of two vectors. It is computed as:

$$
\operatorname{cosine\ similarity}(a,b)
=
\frac{a \cdot b}{\|a\|\|b\|}
$$

The result ranges from $-1$ to $1$ in general, though many embedding models produce mostly nonnegative similarities in practice. A value closer to $1$ means the vectors point in similar directions.

Cosine similarity is popular because it focuses on the pattern of a vector’s values rather than its overall length. That’s often useful for embeddings, where length can vary for reasons that aren’t the main signal of semantic similarity.

### Practical example

Suppose you have a support FAQ and want to find the best entry for a user’s question:

1. Embed each FAQ question once and store its vector.
2. Embed the user’s question.
3. Compute cosine similarity between the user vector and each stored FAQ vector.
4. Return the FAQ with the highest score, perhaps only if it exceeds a chosen threshold.

This is a basic form of semantic search. It can find relevant wording even when the user doesn’t use the FAQ’s exact terms.

**Pitfall:** Cosine similarity is not a guarantee that two texts mean the same thing. Scores depend on the embedding model and the data, and a high score can still match a related-but-wrong item. Check results on examples from your own use case, and treat any threshold as something to validate rather than a universal rule. Also, if vectors are already normalized to unit length, cosine similarity is just their dot product.

## Advanced level

- Latency: 3793 ms
- Tokens: 126 input, 381 output, 507 total

Text embeddings are dense vectors that represent the meaning or usage of text. An embedding model maps text—such as a word, sentence, or document—to a fixed-length vector:

$$
f(\text{text}) \in \mathbb{R}^d
$$

The model is trained so that texts with related meanings or contexts tend to have nearby vectors. For example, “How do I reset my password?” and “I can’t log in—how can I change my password?” may have similar embeddings even though their wording differs. This makes embeddings useful for semantic search, clustering, recommendation, and retrieval-augmented generation.

**Cosine similarity** compares the directions of two vectors:

$$
\operatorname{cos}(x,y)
= \frac{x \cdot y}{\|x\|_2 \|y\|_2}
$$

It ranges from $-1$ to $1$ mathematically, though many embedding models produce similarities mostly in a narrower, model-dependent range.

Why use it:

- **It focuses on direction, not magnitude.** If vector length is not intended to encode confidence or importance, cosine similarity avoids treating larger norms as automatically more similar.
- **It is convenient for semantic comparisons.** With L2-normalized embeddings, cosine similarity is just the dot product, which is efficient to compute and works well with approximate-nearest-neighbor indexes.
- **It is scale-invariant.** Multiplying either vector by a positive scalar does not change the score.

Cosine similarity is not universally best. Some models are trained for dot-product or Euclidean-distance comparisons, and vector magnitude may carry useful information. Use the similarity metric recommended for the embedding model, and validate retrieval quality on your own data. Also, a high cosine score means “close according to this model,” not necessarily “factually equivalent.”

**Model:** gpt-6-luna

**Question:** Why do databases use indexes?

## Intermediate level

- Latency: 3165 ms
- Tokens: 124 input, 266 output, 390 total

Databases use **indexes to find rows faster** without scanning the entire table.

Imagine a table of a million customers and a query:

```sql
SELECT * FROM customers WHERE email = 'lee@example.com';
```

Without an index on `email`, the database may check rows one by one until it finds a match. That’s a **table scan**.

With an index, the database keeps an auxiliary structure—often a B-tree—that maps email values to the locations of matching rows. It can navigate to the right part of the index and then fetch the row, typically checking far fewer entries.

```sql
CREATE INDEX customers_email_idx ON customers (email);
```

Indexes can also help with sorting and joins, depending on the query and index layout.

**Trade-off:** indexes take extra storage and make writes more expensive. When a row is inserted, deleted, or an indexed value changes, the database must update the index too. So indexes are most useful for columns that are frequently searched, joined, or sorted—not necessarily every column.

**Pitfall:** an index isn’t guaranteed to make a query faster. If a query returns a large fraction of a table, scanning the table may be cheaper than repeatedly looking up rows through the index. The database’s query planner decides which approach to use.
