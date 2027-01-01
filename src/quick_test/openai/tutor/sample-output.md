# Sample output from Tutor script and prompt

## Lab input

**Model:** gpt-4o-mini

**Question:** What are text embeddings, and why use cosine similarity with them?

## Beginner level

- Latency: 5059 ms
- Tokens: 138 input, 196 output, 334 total

Text embeddings are a way to represent words or phrases as numerical vectors in a continuous space, making it easier for machines to understand text. Imagine each word has an arrow that points in a specific direction. The direction of the arrow captures the meaning of the word based on its context, while the length of the arrow could reflect how prominent or frequently used that word is. For example, the words "king" and "queen" might have arrows pointing in similar directions within a space, indicating they carry related meanings.

Cosine similarity is a method to measure how closely two arrows (or text embeddings) point towards each other, regardless of their length. This means that even if one word is much longer or more frequently used than another, if they point in the same direction, they are considered similar. So, when you compare two text embeddings using cosine similarity, you’re not proving that they mean the same thing, but rather that they share some meaningful similarities in context or usage.

## Intermediate level

- Latency: 17533 ms
- Tokens: 136 input, 1057 output, 1193 total

Text embeddings are numerical representations of text that capture semantic meaning, allowing various machine learning tasks, such as text classification, sentiment analysis, and information retrieval. Instead of treating text as mere strings of characters, embeddings convert text into dense vectors (arrays of numbers), where semantically similar texts are closer together in the vector space.

### Mechanism of Text Embeddings

**1. How Are They Created?**
Text embeddings can be generated using models like Word2Vec, GloVe (Global Vectors for Word Representation), or newer transformers like BERT (Bidirectional Encoder Representations from Transformers). These models learn to represent text by analyzing their context within large data sets.

For example:
- **Word2Vec** looks at a word's context (the words surrounding it) and generates a vector that encodes these relationships.
- **BERT** uses transformers to consider the entire context of a sentence, which allows it to capture nuanced meanings.

**2. Example of Text Embeddings**
Suppose we have three short texts:
1. "I love pizza."
2. "Pizza is great."
3. "I dislike broccoli."

After embedding, we get something like:

- **Text 1:** `[0.9, 0.1, 0.2]`
- **Text 2:** `[0.8, 0.2, 0.3]`
- **Text 3:** `[0.1, 0.5, 0.8]`

### Why Use Cosine Similarity with Embeddings?

Cosine similarity is a metric that measures the angle between two non-zero vectors in a multi-dimensional space, providing a way to assess how similar the two vectors (and thus the texts they represent) are, independent of their magnitude. The formula for cosine similarity is:

\[
\text{cosine_similarity}(A, B) = \frac{A \cdot B}{||A|| ||B||}
\]

Where:
- \(A \cdot B\) is the dot product of vectors \(A\) and \(B\).
- \(||A||\) and \(||B||\) are the magnitudes (norms) of the vectors.

### Practical Example of Cosine Similarity Calculation

Using our sample vectors for Text 1 and Text 2:
- Text 1: `[0.9, 0.1, 0.2]`
- Text 2: `[0.8, 0.2, 0.3]`

1. **Calculate the dot product:**
   \[
   A \cdot B = (0.9 \times 0.8) + (0.1 \times 0.2) + (0.2 \times 0.3) = 0.72 + 0.02 + 0.06 = 0.8
   \]

2. **Calculate the magnitudes:**
   \[
   ||A|| = \sqrt{(0.9^2) + (0.1^2) + (0.2^2)} = \sqrt{0.81 + 0.01 + 0.04} = \sqrt{0.86} \approx 0.93
   \]
   \[
   ||B|| = \sqrt{(0.8^2) + (0.2^2) + (0.3^2)} = \sqrt{0.64 + 0.04 + 0.09} = \sqrt{0.77} \approx 0.88
   \]

3. **Calculate cosine similarity:**
   \[
   \text{cosine_similarity}(A, B) = \frac{0.8}{0.93 \times 0.88} \approx \frac{0.8}{0.8184} \approx 0.978
   \]

### Implications of Cosine Similarity

- **Mathematical meaning:** A cosine similarity of 0.978 suggests that these two texts are very similar in terms of their vector representation, thus indicating they convey similar meanings.
- **Interpretative meaning:** However, just because two texts are similar does not mean they have the same sentiment or purpose. For example, "I love pizza" and "Pizza is great" suggest a positive sentiment about pizza but could differ in context or specific nuance.

### Pitfall: Misinterpreting Cosine Similarity

A common pitfall is assuming high cosine similarity means identical meanings. For instance:
- High similarity scores might exist between phrases with similar contexts, but their overall implications can be notably different (e.g., "I enjoy running" vs. "Running is exhausting").
- Additionally, if two embeddings are normalized (e.g., scaling them to unit length), the cosine similarity might become the only thing considered, potentially losing the actual magnitude of individual vectors that may possess important information.

In summary, text embeddings transform textual data into a mathematical form suitable for various ML applications, and cosine similarity provides a useful, dimension-independent measure of similarity. Use this alongside other features and context for comprehensive insights!

## Advanced level

- Latency: 13336 ms
- Tokens: 148 input, 853 output, 1001 total

Text embeddings are dense vector representations of text, typically sentences, phrases, or words, which capture their semantic meaning in a continuous vector space. Traditional one-hot encodings represent words as sparse vectors that do not denote any relational context, whereas embeddings, such as those produced by models like word2vec, GloVe, or BERT, allow for capturing similarities based on context and usage.

### Mathematical Formulation

Mathematically, an embedding for a piece of text can be represented as a vector \(\mathbf{v} \in \mathbb{R}^d\), where \(d\) is the dimensionality of the embedding space. The transformation from text to vector can be done through neural architectures that consider the surrounding context of the words or phrases.

When assessing the similarity between two text embeddings, we often use cosine similarity, defined as:

\[
\text{Cosine Similarity}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\| \|\mathbf{v}\|}
\]

where \(\mathbf{u}\) and \(\mathbf{v}\) are the embeddings for two text items, \(\cdot\) denotes the dot product, and \(\|\cdot\|\) is the L2 norm of a vector.

### Equivalence to Dot Product of L2-Normalized Vectors

This formulation can also be seen as the dot product of two normalized vectors. If we normalize both vectors:

\[
\hat{\mathbf{u}} = \frac{\mathbf{u}}{\|\mathbf{u}\|}, \quad \hat{\mathbf{v}} = \frac{\mathbf{v}}{\|\mathbf{v}\|}
\]

then the cosine similarity simplifies to:

\[
\text{Cosine Similarity}(\mathbf{u}, \mathbf{v}) = \hat{\mathbf{u}} \cdot \hat{\mathbf{v}}
\]

Here, this measure captures the orientation of the vectors in the embedding space, indicating how similar the two text items are based solely on their direction, irrespective of their magnitude.

### Meaning and Interpretation

**Cosine Similarity Measurement**:
1. **Mathematical Aspect**: Cosine similarity quantifies how closely aligned the two vectors are. Values range from -1 to 1, where 1 indicates perfect alignment (same direction), 0 indicates orthogonality (no similarity), and -1 indicates opposite directions.

2. **Contextual Meaning**: High cosine similarity suggests that the two pieces of text convey similar meanings or contexts, as it reflects how the language is used rather than merely the content or length of the text.

### Cases Where Preserving Vector Magnitude Matters

While cosine similarity is useful for understanding the semantic similarity among texts, there are cases where preserving the vector magnitude becomes important:

1. **Document Length**: In some tasks, such as information retrieval, longer documents may be inherently more informative regardless of similarity. Here, larger embeddings (higher magnitudes) might indicate more extensive content.

2. **Weighted Importance**: In scenarios like sentiment analysis, the absolute frequency of words (reflected in the vector magnitude) can affect the analysis. For example, a sentiment scoring model may want to consider not just whether certain words are present but also how many times they appear, potentially affecting the sentiment score.

### Trade-offs and Limitations

- **Cosine Similarity Limitation**: It is insensitive to changes in magnitude, which might lead to losses in information regarding the size of the text or the relative frequency of terms.
- **Noise from Context**: In high-dimensional spaces, especially with deep learning models, the curse of dimensionality may lead to embeddings clustering in ways that don't always perfectly align with semantic meaning.
- **Assumptions**: It’s assumed that embeddings are pre-trained on sufficiently large and relevant corpora to ensure meaningful relationships exist in the vector space.

In summary, text embeddings facilitate nuanced semantic analysis, and cosine similarity serves as a robust metric for determining similarity based on orientation while having specific trade-offs and limitations concerning magnitude preservation.
