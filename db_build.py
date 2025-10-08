"""
db_build.py
Creates the database schema for the podcast recommender system
"""
import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv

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

def create_pgvector_extension(conn):
    """Create the pgvector extension"""
    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        conn.commit()
        print("✓ pgvector extension created")

def create_podcast_table(conn):
    """Create the podcast table"""
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS podcast (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL
    );
    """

    with conn.cursor() as cur:
        cur.execute(create_table_sql)
        conn.commit()
        print("✓ podcast table created")

def create_segment_table(conn):
    """Create the segment table with vector embedding"""
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS segment (
        id TEXT PRIMARY KEY,
        start_time REAL,
        end_time REAL,
        content TEXT,
        embedding vector(128),
        podcast_id TEXT REFERENCES podcast(id) ON DELETE CASCADE
    );
    """

    with conn.cursor() as cur:
        cur.execute(create_table_sql)
        conn.commit()
        print("✓ segment table created")

def create_indexes(conn):
    """Create indexes for better query performance"""
    with conn.cursor() as cur:
        # Index on podcast_id for faster joins
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_segment_podcast_id
            ON segment(podcast_id);
        """)

        # Vector index for faster similarity searches (using HNSW algorithm)
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_segment_embedding
            ON segment USING hnsw (embedding vector_l2_ops);
        """)

        conn.commit()
        print("✓ Indexes created")

def drop_tables(conn):
    """Drop existing tables if they exist (useful for rebuilding)"""
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS segment CASCADE;")
        cur.execute("DROP TABLE IF EXISTS podcast CASCADE;")
        conn.commit()
        print("✓ Existing tables dropped")

def main():
    """Main function to build the database schema"""
    print("Building database schema...")

    try:
        conn = get_db_connection()
        print("✓ Database connection established")

        # Optional: drop existing tables for fresh start
        # Uncomment the next line if you want to rebuild from scratch
        # drop_tables(conn)

        # Create extension and tables
        create_pgvector_extension(conn)
        create_podcast_table(conn)
        create_segment_table(conn)
        create_indexes(conn)

        conn.close()
        print("\n✓ Database schema created successfully!")

    except Exception as e:
        print(f"✗ Error building database: {e}")
        raise

if __name__ == "__main__":
    main()
