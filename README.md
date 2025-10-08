# Podcast Recommender System

A vector-based podcast recommendation system using PostgreSQL with pgvector extension and the Lex Fridman Podcast dataset.

## Overview

This project implements a semantic search and recommendation system for podcast segments using:
- **PostgreSQL** with **pgvector** extension for vector similarity search
- **OpenAI embeddings** (128-dimensional vectors) for semantic representation
- **832,839 podcast segments** from 346 Lex Fridman podcast episodes

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Database Connection

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` with your TimescaleDB credentials:

```
DB_HOST=your_timescale_host
DB_PORT=5432
DB_NAME=tsdb
DB_USER=tsdbadmin
DB_PASSWORD=your_password
```

### 3. Download Dataset

Download the following files and place them in a `data/` directory:

- **Batch request files**: `batch_request_00.jsonl`, `batch_request_01.jsonl`, etc.
  - Contains podcast metadata and transcript text
  - Download from the course materials

- **Embeddings file**: `embeddings.jsonl`
  - Contains 128-dimensional vector embeddings for each segment
  - Download from the course materials

Your directory structure should look like:
```
podcast_recommender/
├── data/
│   ├── batch_request_00.jsonl
│   ├── batch_request_01.jsonl
│   ├── ...
│   └── embeddings.jsonl
├── db_build.py
├── db_insert.py
├── db_query.py
├── .env
└── requirements.txt
```

## Usage

### Step 1: Build Database Schema

```bash
python db_build.py
```

This will:
- Enable the pgvector extension
- Create `podcast` and `segment` tables
- Create indexes for efficient similarity search

### Step 2: Load Data

```bash
python db_insert.py
```

This will:
- Load podcast metadata from batch_request files
- Load embeddings from embeddings.jsonl
- Insert 346 podcasts and 832,839 segments into the database
- Note: This may take several minutes

### Step 3: Run Queries

```bash
python db_query.py
```

This will execute all 6 queries and display results:
- Q1: 5 most similar segments to segment "267:476"
- Q2: 5 most dissimilar segments to segment "267:476"
- Q3: 5 most similar segments to segment "48:511"
- Q4: 5 most similar segments to segment "51:56"
- Q5: 5 most similar episodes to segments "267:476", "48:511", "51:56"
- Q6: 5 most similar episodes to episode "VeH7qKZr0WI"

## Database Schema

### `podcast` table
- `id` (TEXT, PRIMARY KEY): Unique podcast identifier
- `title` (TEXT): Podcast episode title

### `segment` table
- `id` (TEXT, PRIMARY KEY): Unique segment identifier (format: "podcast_idx:segment_idx")
- `start_time` (REAL): Segment start timestamp
- `end_time` (REAL): Segment end timestamp
- `content` (TEXT): Transcript text
- `embedding` (VECTOR(128)): 128-dimensional embedding vector
- `podcast_id` (TEXT, FOREIGN KEY): References podcast.id

## How It Works

### Vector Similarity Search

The system uses **L2 distance** (`<->` operator) to measure similarity between embeddings:
- Smaller distances = more similar content
- Larger distances = less similar content

### Episode-Level Similarity

To find similar episodes, the system:
1. Averages all segment embeddings within each episode
2. Compares the average embeddings using L2 distance

This approach captures the overall semantic theme of each podcast episode.

## Example Queries

### Finding Similar Segments

```python
# Find segments similar to "that if we were to meet alien life at some point"
results = q1_most_similar_segments(conn, "267:476")
```

### Finding Similar Episodes

```python
# Find episodes similar to Balaji Srinivasan episode
results = q6_similar_episodes_to_episode(conn, "VeH7qKZr0WI")
```

## Performance Optimization

The system includes:
- **HNSW index** on segment embeddings for fast similarity search
- **pgcopy** for bulk data insertion (100x faster than row-by-row inserts)
- Index on `podcast_id` for efficient joins

## Technologies Used

- **PostgreSQL** with **pgvector**: Vector database
- **psycopg2**: PostgreSQL Python client
- **pandas**: Data manipulation
- **pgcopy**: High-performance bulk insertion
- **OpenAI embeddings**: Text-to-vector conversion

## Deliverables

1. **Source code**: All `.py` files
2. **Query results**: Output from running `db_query.py`

## Troubleshooting

### Connection Issues
- Verify your `.env` file has correct credentials
- Ensure TimescaleDB instance is running and accessible
- Check firewall settings allow connections to port 5432

### Missing Data
- Verify all data files are in the `data/` directory
- Check file names match expected patterns (`batch_request_*.jsonl`, `embeddings.jsonl`)

### Slow Performance
- Ensure indexes are created (run `db_build.py`)
- Check database has sufficient resources
- Consider using a larger TimescaleDB instance for better performance

## License

Educational project for CS course.
