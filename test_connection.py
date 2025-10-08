"""
test_connection.py
Quick script to test database connection
"""
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def test_connection():
    """Test database connection"""
    print("Testing database connection...")

    try:
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT', 5432),
            database=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD')
        )

        print("✓ Connection successful!")

        # Check if pgvector is available
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM pg_extension WHERE extname = 'vector';")
            result = cur.fetchone()

            if result:
                print("✓ pgvector extension is installed")
            else:
                print("✗ pgvector extension is NOT installed")
                print("  You may need to enable it manually or choose a different database")

        # Check table existence
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name IN ('podcast', 'segment');
            """)
            tables = [row[0] for row in cur.fetchall()]

            if tables:
                print(f"✓ Found tables: {', '.join(tables)}")

                # Get counts
                for table in tables:
                    cur.execute(f"SELECT COUNT(*) FROM {table};")
                    count = cur.fetchone()[0]
                    print(f"  {table}: {count} rows")
            else:
                print("✗ No tables found. Run db_build.py first.")

        conn.close()
        return True

    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print("\nPlease check your .env file and database credentials.")
        return False

if __name__ == "__main__":
    test_connection()
