"""
db_insert.py
Loads podcast and segment data into the database
"""
import psycopg2
from psycopg2.extras import execute_values
import pandas as pd
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from pgcopy import CopyManager
import glob

# Load environment variables
load_dotenv()

def get_db_connection():
    """Create and return a database connection"""
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT', 5432),
        database=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD')
    )
    return conn

def fast_pg_insert(conn, table_name, df, columns):
    """
    Fast bulk insert using pgcopy

    Args:
        conn: database connection
        table_name: name of the table to insert into
        df: pandas dataframe with data
        columns: list of column names in order
    """
    # Convert dataframe to list of tuples
    records = [tuple(x) for x in df[columns].to_numpy()]

    # Use CopyManager for fast insert
    mgr = CopyManager(conn, table_name, columns)
    mgr.copy(records)
    conn.commit()

def load_batch_request_files(data_dir='data'):
    """
    Load all batch_request_*.jsonl files
    Returns a list of all request records
    """
    batch_files = glob.glob(os.path.join(data_dir, 'batch_request_*.jsonl'))

    if not batch_files:
        print(f"Warning: No batch_request_*.jsonl files found in {data_dir}")
        return []

    all_requests = []

    for batch_file in sorted(batch_files):
        print(f"Loading {batch_file}...")
        with open(batch_file, 'r') as f:
            for line in f:
                record = json.loads(line)
                all_requests.append(record)

    print(f"✓ Loaded {len(all_requests)} records from batch_request files")
    return all_requests

def load_embeddings_file(embeddings_file='data/embeddings.jsonl'):
    """
    Load embeddings from embeddings.jsonl file
    Returns a dictionary mapping custom_id to embedding vector
    """
    embeddings = {}

    if not os.path.exists(embeddings_file):
        print(f"Warning: Embeddings file not found at {embeddings_file}")
        return embeddings

    print(f"Loading embeddings from {embeddings_file}...")
    with open(embeddings_file, 'r') as f:
        for line in f:
            record = json.loads(line)
            custom_id = record['custom_id']
            embedding = record['response']['body']['data'][0]['embedding']
            embeddings[custom_id] = embedding

    print(f"✓ Loaded {len(embeddings)} embeddings")
    return embeddings

def extract_podcasts(requests):
    """
    Extract unique podcasts from request records
    Returns a pandas DataFrame with columns: id, title
    """
    podcasts_dict = {}

    for req in requests:
        metadata = req['body']['metadata']

        # Get podcast_id from metadata
        podcast_id = metadata.get('podcast_id', '')

        # Get title from metadata
        title = metadata.get('title', metadata.get('podcast_title', ''))

        if podcast_id and podcast_id not in podcasts_dict:
            podcasts_dict[podcast_id] = title

    # Convert to dataframe
    df = pd.DataFrame([
        {'id': podcast_id, 'title': title}
        for podcast_id, title in podcasts_dict.items()
    ])

    print(f"✓ Extracted {len(df)} unique podcasts")
    return df

def extract_segments(requests, embeddings):
    """
    Extract segments from request records and merge with embeddings
    Returns a pandas DataFrame with columns: id, start_time, end_time, content, embedding, podcast_id
    """
    segments = []

    for req in requests:
        custom_id = req['custom_id']

        # Skip if no embedding found
        if custom_id not in embeddings:
            continue

        metadata = req['body']['metadata']
        content = req['body']['input']

        # Get podcast_id from metadata
        podcast_id = metadata.get('podcast_id', '')

        segment = {
            'id': custom_id,
            'start_time': metadata.get('start_time'),
            'end_time': metadata.get('end_time', metadata.get('stop_time')),
            'content': content,
            'embedding': embeddings[custom_id],
            'podcast_id': podcast_id
        }

        segments.append(segment)

    df = pd.DataFrame(segments)
    print(f"✓ Extracted {len(df)} segments")
    return df

def insert_podcasts(conn, df):
    """Insert podcasts into the database"""
    print("Inserting podcasts...")

    # Check if any podcasts already exist
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM podcast")
        existing_count = cur.fetchone()[0]

        if existing_count > 0:
            print(f"  Found {existing_count} existing podcasts, skipping insert...")
            return

    # Use fast bulk insert
    fast_pg_insert(conn, 'podcast', df, ['id', 'title'])
    print(f"✓ Inserted {len(df)} podcasts")

def insert_segments(conn, df):
    """Insert segments into the database"""
    print("Inserting segments (this may take a few minutes)...")

    # Check if segments already fully loaded
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM segment")
        existing_count = cur.fetchone()[0]

        if existing_count >= len(df):
            print(f"  Found {existing_count} existing segments (>= {len(df)}), skipping insert...")
            return
        elif existing_count > 0:
            print(f"  Found {existing_count} partial segments, will complete insertion...")

    # Prepare data - convert embedding lists to strings for pgvector
    print("  Preparing data...")
    df['embedding_str'] = df['embedding'].apply(lambda x: '[' + ','.join(map(str, x)) + ']')

    # Convert to list of tuples
    data = list(df[['id', 'start_time', 'end_time', 'content', 'embedding_str', 'podcast_id']].itertuples(index=False, name=None))

    print(f"  Inserting {len(data)} segments in batches...")
    # Insert in larger batches for better performance
    batch_size = 5000
    with conn.cursor() as cur:
        for i in range(0, len(data), batch_size):
            batch = data[i:i+batch_size]
            execute_values(
                cur,
                "INSERT INTO segment (id, start_time, end_time, content, embedding, podcast_id) VALUES %s ON CONFLICT (id) DO NOTHING",
                batch,
                page_size=batch_size
            )
            print(f"  Progress: {min(i + batch_size, len(data))}/{len(data)} segments processed")
            conn.commit()  # Commit each batch

    # Get final count
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM segment")
        final_count = cur.fetchone()[0]

    print(f"✓ Completed insertion - {final_count} total segments in database")

def main():
    """Main function to load data into the database"""
    print("Loading data into database...")

    try:
        # Load data from files
        requests = load_batch_request_files('data')
        embeddings = load_embeddings_file('data/embeddings.jsonl')

        if not requests:
            print("✗ No request data loaded. Please ensure data files are in the 'data' directory")
            return

        if not embeddings:
            print("✗ No embeddings loaded. Please ensure embeddings.jsonl is in the 'data' directory")
            return

        # Extract and prepare dataframes
        podcasts_df = extract_podcasts(requests)
        segments_df = extract_segments(requests, embeddings)

        # Connect to database
        conn = get_db_connection()
        print("✓ Database connection established")

        # Insert data
        insert_podcasts(conn, podcasts_df)
        insert_segments(conn, segments_df)

        # Verify insertions
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM podcast")
            podcast_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM segment")
            segment_count = cur.fetchone()[0]

            print(f"\n✓ Data loaded successfully!")
            print(f"  Podcasts: {podcast_count}")
            print(f"  Segments: {segment_count}")

        conn.close()

    except Exception as e:
        print(f"✗ Error loading data: {e}")
        raise

if __name__ == "__main__":
    main()
