# Podcast Recommender System - Lab Instructions

## Quick Start Guide

Follow these steps to complete the lab:

### Step 1: Set Up TimescaleDB

1. Sign up for a free trial at [TimescaleDB](https://www.timescale.com/)
2. Create a new database instance
3. Save your connection credentials

### Step 2: Configure Environment

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your TimescaleDB credentials:
   ```
   DB_HOST=your-instance.timescaledb.io
   DB_PORT=5432
   DB_NAME=tsdb
   DB_USER=tsdbadmin
   DB_PASSWORD=your_password
   ```

### Step 3: Download Data Files

Download these files from the course materials and place them in a `data/` folder:

1. **batch_request_00.jsonl** - Podcast segments and metadata
2. **batch_request_01.jsonl** - More segments (if available)
3. **embeddings.jsonl** - Pre-computed 128-dimensional embeddings

Create the data directory:
```bash
mkdir data
```

Then place the downloaded files inside:
```
podcast_recommender/
└── data/
    ├── batch_request_00.jsonl
    ├── batch_request_01.jsonl
    └── embeddings.jsonl
```

### Step 4: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or if using conda:
```bash
conda create -n podcast_rec python=3.9
conda activate podcast_rec
pip install -r requirements.txt
```

### Step 5: Build Database Schema

```bash
python db_build.py
```

Expected output:
```
Building database schema...
✓ Database connection established
✓ pgvector extension created
✓ podcast table created
✓ segment table created
✓ Indexes created
✓ Database schema created successfully!
```

### Step 6: Load Data

```bash
python db_insert.py
```

Expected output:
```
Loading data into database...
Loading data/batch_request_00.jsonl...
Loading data/batch_request_01.jsonl...
✓ Loaded 832839 records from batch_request files
Loading embeddings from data/embeddings.jsonl...
✓ Loaded 832839 embeddings
✓ Extracted 346 unique podcasts
✓ Extracted 832839 segments
✓ Database connection established
Inserting podcasts...
✓ Inserted 346 podcasts
Inserting segments (this may take a few minutes)...
✓ Inserted 832839 segments

✓ Data loaded successfully!
  Podcasts: 346
  Segments: 832839
```

**Note**: Loading 832K+ segments may take 5-15 minutes depending on your connection speed.

### Step 7: Run Queries

```bash
python db_query.py
```

This will execute all 6 queries and print results to the console.

### Step 8: Save Results

To save the query results to a file:

```bash
python db_query.py > query_results.txt
```

## Lab Questions

Your queries should answer these questions using **L2 distance**:

### Q1: Most Similar Segments to "267:476"
- Input text: "that if we were to meet alien life at some point"
- Return: podcast name, segment id, segment text, start time, end time, distance

### Q2: Most Dissimilar Segments to "267:476"
- Same input as Q1
- Return: 5 most dissimilar segments (highest distances)

### Q3: Most Similar Segments to "48:511"
- Input: "Is it is there something especially interesting and profound to you in terms of our current deep learning neural network..."
- Return: Same format as Q1

### Q4: Most Similar Segments to "51:56"
- Input: "But what about like the fundamental physics of dark energy? Is there any understanding of what the heck it is?"
- Return: Same format as Q1

### Q5: Most Similar Episodes to Segments
- Find 5 most similar episodes for each of these segments:
  - "267:476"
  - "48:511"
  - "51:56"
- Return: Podcast title and distance
- **Hint**: Average embeddings within each episode, then compute distance

### Q6: Most Similar Episodes to Episode "VeH7qKZr0WI"
- Input: "Balaji Srinivasan: How to Fix Government, Twitter, Science, and the FDA | Lex Fridman Podcast #331"
- Return: 5 most similar episodes with title and distance
- **Hint**: Similar averaging approach as Q5

## Implementation Notes

### Key Concepts

1. **L2 Distance Operator**: Use `<->` in PostgreSQL for L2 distance
   ```sql
   SELECT embedding <-> query_embedding AS distance
   ```

2. **Averaging Embeddings**: Use `AVG()` function on vector columns
   ```sql
   SELECT AVG(embedding) FROM segment WHERE podcast_id = '...'
   ```

3. **Excluding Query Document**: Always exclude the query segment/episode from results
   ```sql
   WHERE id != %s  -- for segments
   WHERE podcast_id != %s  -- for episodes
   ```

### Performance Tips

- The HNSW index on embeddings makes similarity search very fast
- Use `LIMIT 5` to get only top 5 results
- pgcopy makes bulk inserts ~100x faster than row-by-row

### Common Issues

**Issue**: "Extension vector does not exist"
- **Solution**: Make sure TimescaleDB instance has pgvector enabled. Some PostgreSQL instances don't support it.

**Issue**: "No such file or directory: 'data/embeddings.jsonl'"
- **Solution**: Download data files and place them in a `data/` directory

**Issue**: Connection timeout
- **Solution**: Check firewall settings, verify host/port in `.env`

**Issue**: "Relation 'segment' does not exist"
- **Solution**: Run `db_build.py` before `db_insert.py`

## What to Submit

1. **Code Files**:
   - `db_build.py`
   - `db_insert.py`
   - `db_query.py`
   - `.env.example` (DO NOT submit your actual `.env` with passwords!)

2. **Results Document** (PDF):
   - Query results for Q1-Q6
   - Include: segment IDs, text snippets, distances
   - Can be created from `query_results.txt` output

## Grading Criteria

- **Database Schema** (20%): Correct table structure with vector type
- **Data Loading** (20%): Successfully load all podcasts and segments
- **Query Implementation** (40%): All 6 queries work correctly
- **Query Results** (20%): Correct results with proper formatting

## Additional Resources

- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [TimescaleDB Documentation](https://docs.timescale.com/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)
- [OpenAI Embeddings API](https://platform.openai.com/docs/guides/embeddings)

## Getting Help

If you encounter issues:

1. Check the **Troubleshooting** section in README.md
2. Verify all dependencies are installed
3. Ensure data files are in correct location
4. Check database connection credentials
5. Review query syntax for typos

Good luck!
