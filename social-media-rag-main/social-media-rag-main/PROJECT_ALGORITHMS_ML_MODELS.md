# Project Algorithms & ML Models Documentation

## Overview
This Social Media RAG project implements several algorithms and ML models for analyzing social media content, performing sentiment analysis, and providing intelligent query responses.

---

## 1. RAG (Retrieval-Augmented Generation) System

### Model Used:
- **SentenceTransformer**: `all-MiniLM-L6-v2`
  - Pre-trained transformer model (384-dimensional embeddings)
  - Fine-tuned on semantic similarity tasks
  - Optimized for fast inference and good quality embeddings

### Algorithms:

#### a) **Text Embedding Generation**
```python
# Location: app/models/rag_system.py, line 25
embedding = self.embedding_model.encode([doc_text])[0]
```
- **Input**: Social media post text (formatted with platform, author, content, engagement)
- **Output**: 384-dimensional dense vector representation
- **Purpose**: Convert text into numerical form for similarity comparison

#### b) **Cosine Similarity for Retrieval**
```python
# Location: app/models/rag_system.py, line 38, 85-87
sim = self._cosine_similarity(query_emb, post['embedding'])
```
- **Formula**: `cos(θ) = (A·B) / (||A|| × ||B||)`
- **Input**: Query embedding vector, Post embedding vector
- **Output**: Similarity score between -1 and 1 (higher = more similar)
- **Purpose**: Find most relevant posts for a given query

#### c) **Top-K Retrieval Algorithm**
```python
# Location: app/models/rag_system.py, line 32-50
top_posts = sorted(similarities, key=lambda x: x[0], reverse=True)[:n_results]
```
- **Algorithm**: Sort by similarity score (descending) and select top 5
- **Output**: List of top 5 most relevant posts with similarity scores

#### d) **LLM-based Response Generation** (Optional)
```python
# Location: app/models/rag_system.py, line 52-73
openai.ChatCompletion.create(model="gpt-3.5-turbo", ...)
```
- **Model**: OpenAI GPT-3.5-turbo (when API key provided)
- **Input**: User query + Top 5 relevant posts as context
- **Output**: Natural language response analyzing trends
- **Fallback**: Simple template-based response if no API key

---

## 2. Sentiment Analysis

### Algorithm Used:
- **Flesch Reading Ease Score** (from `textstat` library)
  - Readability metric that analyzes text complexity
  - Based on sentence length and syllable count

### Implementation:
```python
# Location: data/processing/sentiment_analyzer.py, line 12-18
score = flesch_reading_ease(p["text"])
if score >= 60:
    p["sentiment"] = "positive"
elif score >= 45:
    p["sentiment"] = "neutral"
else:
    p["sentiment"] = "negative"
```

### Logic:
- **Score ≥ 60**: Positive sentiment (easy to read = positive)
- **Score 45-59**: Neutral sentiment
- **Score < 45**: Negative sentiment (difficult to read = negative)

### Output:
- Each post gets a `sentiment` field: "positive", "neutral", or "negative"

---

## 3. Content Filtering

### Algorithm:
- **Blacklist-based Profanity Filter**
```python
# Location: data/processing/content_filter.py, line 6-7
return [p for p in posts if not any(b in p["text"].lower() for b in BLACKLIST)]
```

### Method:
- Case-insensitive substring matching
- Filters out posts containing blacklisted words

### Output:
- Filtered list of posts (profanity removed)

---

## 4. Analytics & Statistical Algorithms

### a) **Trending Topics Computation**
```python
# Location: frontend/streamlit_app.py, line 139-162
agg = posts_df.groupby('topic').agg(
    mentions=('id', 'count'),
    avg_engagement=('engagement', 'mean'),
    sentiment_score=('sentiment', lambda x: (x == 'positive').sum() - (x == 'negative').sum())
)
```
- **Algorithm**: Group by topic, aggregate statistics
- **Output**: DataFrame with mentions, average engagement, sentiment score per topic

### b) **Engagement Timeline (Time-Series Resampling)**
```python
# Location: frontend/streamlit_app.py, line 165-176
timeline = df.resample('6H', on='created_at').agg(total_engagement=('engagement', 'sum'))
```
- **Algorithm**: Time-series resampling (6-hour intervals)
- **Output**: Total engagement aggregated per 6-hour period

### c) **Platform Distribution**
```python
# Location: frontend/streamlit_app.py, line 321-323
platform_counts = posts_df.groupby('platform').agg(total_engagement=('engagement', 'sum'))
```
- **Algorithm**: Group by platform, sum engagement
- **Output**: Engagement distribution across platforms

---

## Model Outputs Summary

### 1. RAG System Outputs:
- **Embeddings**: 384-dimensional vectors (for each post and query)
- **Similarity Scores**: Float values between -1 and 1
- **Relevant Posts**: Top 5 posts with similarity scores ≥ 0.0
- **Generated Response**: Natural language text analyzing trends

### 2. Sentiment Analysis Outputs:
- **Sentiment Labels**: "positive", "neutral", or "negative" per post
- **Flesch Score**: Readability score (0-100) per post

### 3. Content Filtering Outputs:
- **Filtered Posts**: Clean list without profanity

### 4. Analytics Outputs:
- **Trending Topics**: DataFrame with topic, mentions, avg_engagement, sentiment_label
- **Engagement Timeline**: DataFrame with timestamp and total_engagement (6H intervals)
- **Platform Distribution**: Pie chart data (platform → total_engagement)

---

## Data Flow Pipeline

```
1. Load Sample Data
   ↓
2. Content Filtering (remove profanity)
   ↓
3. Sentiment Analysis (add sentiment labels)
   ↓
4. RAG System:
   - Generate embeddings for all posts
   - Store in memory
   ↓
5. User Query:
   - Generate query embedding
   - Compute cosine similarity with all posts
   - Retrieve top 5 posts
   - Generate response (LLM or template)
   ↓
6. Analytics:
   - Compute trending topics
   - Generate engagement timeline
   - Calculate platform distribution
```

---

## Performance Characteristics

### Embedding Model (`all-MiniLM-L6-v2`):
- **Embedding Dimension**: 384
- **Model Size**: ~80MB
- **Inference Speed**: Fast (optimized for production)
- **Accuracy**: Good for semantic similarity tasks

### Cosine Similarity:
- **Time Complexity**: O(n) where n = number of posts
- **Space Complexity**: O(d) where d = embedding dimension (384)

### Retrieval:
- **Top-K Selection**: O(n log n) due to sorting
- **K**: 5 (configurable)

---

## Future Improvements

1. **Vector Database**: Replace in-memory storage with ChromaDB/Pinecone for scalability
2. **Better Sentiment Analysis**: Use transformer-based models (BERT, RoBERTa) instead of readability scores
3. **Caching**: Cache embeddings to avoid recomputation
4. **Batch Processing**: Process posts in batches for efficiency
5. **Advanced Retrieval**: Hybrid search (keyword + semantic) or re-ranking

