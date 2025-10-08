"""
db_query.py
Queries the database to find similar segments and podcasts
"""
import psycopg2
import os
from dotenv import load_dotenv
import json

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

def print_results(results, query_name):
    """Pretty print query results"""
    print(f"\n{'=' * 80}")
    print(f"{query_name}")
    print(f"{'=' * 80}\n")

    for i, row in enumerate(results, 1):
        print(f"Result {i}:")
        for key, value in row.items():
            if key == 'content':
                # Truncate long content
                content = str(value)
                if len(content) > 200:
                    content = content[:200] + "..."
                print(f"  {key}: {content}")
            elif key == 'distance':
                print(f"  {key}: {value:.6f}")
            else:
                print(f"  {key}: {value}")
        print()

def q1_most_similar_segments(conn, segment_id="267:476"):
    """
    Q1: Find the 5 most similar segments to a given segment
    Input: "that if we were to meet alien life at some point"
    """
    query = """
    WITH query_embedding AS (
        SELECT embedding
        FROM segment
        WHERE id = %s
    )
    SELECT
        p.title AS podcast_name,
        s.id AS segment_id,
        s.content AS segment_text,
        s.start_time,
        s.end_time,
        s.embedding <-> qe.embedding AS distance
    FROM segment s
    JOIN podcast p ON s.podcast_id = p.id
    CROSS JOIN query_embedding qe
    WHERE s.id != %s
    ORDER BY distance ASC
    LIMIT 5;
    """

    with conn.cursor() as cur:
        cur.execute(query, (segment_id, segment_id))
        columns = [desc[0] for desc in cur.description]
        results = [dict(zip(columns, row)) for row in cur.fetchall()]

    return results

def q2_most_dissimilar_segments(conn, segment_id="267:476"):
    """
    Q2: Find the 5 most dissimilar segments to a given segment
    Input: "that if we were to meet alien life at some point"
    """
    query = """
    WITH query_embedding AS (
        SELECT embedding
        FROM segment
        WHERE id = %s
    )
    SELECT
        p.title AS podcast_name,
        s.id AS segment_id,
        s.content AS segment_text,
        s.start_time,
        s.end_time,
        s.embedding <-> qe.embedding AS distance
    FROM segment s
    JOIN podcast p ON s.podcast_id = p.id
    CROSS JOIN query_embedding qe
    WHERE s.id != %s
    ORDER BY distance DESC
    LIMIT 5;
    """

    with conn.cursor() as cur:
        cur.execute(query, (segment_id, segment_id))
        columns = [desc[0] for desc in cur.description]
        results = [dict(zip(columns, row)) for row in cur.fetchall()]

    return results

def q3_similar_segments_48_511(conn, segment_id="48:511"):
    """
    Q3: Find the 5 most similar segments to segment '48:511'
    Input: "Is it is there something especially interesting and profound to you in terms of our current deep learning neural network, artificial neural network approaches and the whatever we do understand about the biological neural network."
    """
    query = """
    WITH query_embedding AS (
        SELECT embedding
        FROM segment
        WHERE id = %s
    )
    SELECT
        p.title AS podcast_name,
        s.id AS segment_id,
        s.content AS segment_text,
        s.start_time,
        s.end_time,
        s.embedding <-> qe.embedding AS distance
    FROM segment s
    JOIN podcast p ON s.podcast_id = p.id
    CROSS JOIN query_embedding qe
    WHERE s.id != %s
    ORDER BY distance ASC
    LIMIT 5;
    """

    with conn.cursor() as cur:
        cur.execute(query, (segment_id, segment_id))
        columns = [desc[0] for desc in cur.description]
        results = [dict(zip(columns, row)) for row in cur.fetchall()]

    return results

def q4_similar_segments_51_56(conn, segment_id="51:56"):
    """
    Q4: Find the 5 most similar segments to segment '51:56'
    Input: "But what about like the fundamental physics of dark energy? Is there any understanding of what the heck it is?"
    """
    query = """
    WITH query_embedding AS (
        SELECT embedding
        FROM segment
        WHERE id = %s
    )
    SELECT
        p.title AS podcast_name,
        s.id AS segment_id,
        s.content AS segment_text,
        s.start_time,
        s.end_time,
        s.embedding <-> qe.embedding AS distance
    FROM segment s
    JOIN podcast p ON s.podcast_id = p.id
    CROSS JOIN query_embedding qe
    WHERE s.id != %s
    ORDER BY distance ASC
    LIMIT 5;
    """

    with conn.cursor() as cur:
        cur.execute(query, (segment_id, segment_id))
        columns = [desc[0] for desc in cur.description]
        results = [dict(zip(columns, row)) for row in cur.fetchall()]

    return results

def q5_similar_episodes_to_segments(conn):
    """
    Q5: For each segment, find the 5 most similar podcast episodes
    Segments: "267:476", '48:511', '51:56'
    """
    segment_ids = ["267:476", "48:511", "51:56"]
    all_results = {}

    for segment_id in segment_ids:
        query = """
        WITH query_embedding AS (
            SELECT embedding
            FROM segment
            WHERE id = %s
        ),
        podcast_avg_embeddings AS (
            SELECT
                p.id AS podcast_id,
                p.title,
                AVG(s.embedding) AS avg_embedding
            FROM podcast p
            JOIN segment s ON p.id = s.podcast_id
            GROUP BY p.id, p.title
        )
        SELECT
            pae.title AS podcast_title,
            pae.avg_embedding <-> qe.embedding AS distance
        FROM podcast_avg_embeddings pae
        CROSS JOIN query_embedding qe
        WHERE pae.podcast_id != (SELECT podcast_id FROM segment WHERE id = %s)
        ORDER BY distance ASC
        LIMIT 5;
        """

        with conn.cursor() as cur:
            cur.execute(query, (segment_id, segment_id))
            columns = [desc[0] for desc in cur.description]
            results = [dict(zip(columns, row)) for row in cur.fetchall()]

        all_results[segment_id] = results

    return all_results

def q6_similar_episodes_to_episode(conn, podcast_id="VeH7qKZr0WI"):
    """
    Q6: Find the 5 most similar podcast episodes to a given episode
    Input: "Balaji Srinivasan: How to Fix Government, Twitter, Science, and the FDA | Lex Fridman Podcast #331"
    """
    query = """
    WITH podcast_avg_embeddings AS (
        SELECT
            p.id AS podcast_id,
            p.title,
            AVG(s.embedding) AS avg_embedding
        FROM podcast p
        JOIN segment s ON p.id = s.podcast_id
        GROUP BY p.id, p.title
    ),
    query_podcast_embedding AS (
        SELECT avg_embedding
        FROM podcast_avg_embeddings
        WHERE podcast_id = %s
    )
    SELECT
        pae.title AS podcast_title,
        pae.avg_embedding <-> qpe.avg_embedding AS distance
    FROM podcast_avg_embeddings pae
    CROSS JOIN query_podcast_embedding qpe
    WHERE pae.podcast_id != %s
    ORDER BY distance ASC
    LIMIT 5;
    """

    with conn.cursor() as cur:
        cur.execute(query, (podcast_id, podcast_id))
        columns = [desc[0] for desc in cur.description]
        results = [dict(zip(columns, row)) for row in cur.fetchall()]

    return results

def main():
    """Run all queries and display results"""
    print("Running podcast recommendation queries...\n")

    try:
        conn = get_db_connection()
        print("✓ Database connection established\n")

        # Q1
        results = q1_most_similar_segments(conn, "267:476")
        print_results(results, "Q1: Five most similar segments to segment '267:476'")

        # Q2
        results = q2_most_dissimilar_segments(conn, "267:476")
        print_results(results, "Q2: Five most dissimilar segments to segment '267:476'")

        # Q3
        results = q3_similar_segments_48_511(conn, "48:511")
        print_results(results, "Q3: Five most similar segments to segment '48:511'")

        # Q4
        results = q4_similar_segments_51_56(conn, "51:56")
        print_results(results, "Q4: Five most similar segments to segment '51:56'")

        # Q5
        print(f"\n{'=' * 80}")
        print("Q5: Five most similar episodes to each segment")
        print(f"{'=' * 80}\n")

        q5_results = q5_similar_episodes_to_segments(conn)
        for segment_id, results in q5_results.items():
            print(f"\nSegment '{segment_id}':")
            print("-" * 40)
            for i, row in enumerate(results, 1):
                print(f"  {i}. {row['podcast_title']}")
                print(f"     Distance: {row['distance']:.6f}")

        # Q6
        results = q6_similar_episodes_to_episode(conn, "VeH7qKZr0WI")
        print(f"\n{'=' * 80}")
        print("Q6: Five most similar episodes to episode 'VeH7qKZr0WI'")
        print("(Balaji Srinivasan: How to Fix Government, Twitter, Science, and the FDA)")
        print(f"{'=' * 80}\n")

        for i, row in enumerate(results, 1):
            print(f"{i}. {row['podcast_title']}")
            print(f"   Distance: {row['distance']:.6f}\n")

        conn.close()
        print("\n✓ All queries completed successfully!")

    except Exception as e:
        print(f"✗ Error running queries: {e}")
        raise

if __name__ == "__main__":
    main()
