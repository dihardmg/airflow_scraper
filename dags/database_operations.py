import psycopg2
from psycopg2 import sql
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database connection parameters
DB_PARAMS = {
    'host': 'postgres',
    'database': 'airflow',
    'user': 'airflow',
    'password': 'airflow',
    'port': 5432
}

def create_books_table():
    """
    Create the books table in PostgreSQL database
    """
    create_table_query = """
    CREATE TABLE IF NOT EXISTS books (
        id SERIAL PRIMARY KEY,
        title VARCHAR(500) NOT NULL,
        price DECIMAL(10, 2) NOT NULL,
        rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
        url VARCHAR(500) NOT NULL UNIQUE,
        scraped_at TIMESTAMP NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()
        
        cursor.execute(create_table_query)
        conn.commit()
        
        logger.info("Books table created successfully or already exists")
        
    except Exception as e:
        logger.error(f"Error creating books table: {e}")
        raise
    finally:
        if conn:
            cursor.close()
            conn.close()

def insert_books_data(books_df):
    """
    Insert book data into the books table
    Args:
        books_df: DataFrame containing book data
    Returns:
        Number of records inserted
    """
    if books_df.empty:
        logger.warning("Empty DataFrame provided, no records to insert")
        return 0
    
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()
        
        # Prepare the insert query
        insert_query = sql.SQL("""
            INSERT INTO books (title, price, rating, url, scraped_at)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (url) DO NOTHING
        """)
        
        # Convert DataFrame to list of tuples
        records = [
            (
                row['title'],
                float(row['price']),
                int(row['rating']),
                row['url'],
                datetime.strptime(row['scraped_at'], '%Y-%m-%d %H:%M:%S')
            )
            for _, row in books_df.iterrows()
        ]
        
        # Execute the insert
        cursor.executemany(insert_query, records)
        conn.commit()
        
        inserted_count = cursor.rowcount
        logger.info(f"Successfully inserted {inserted_count} new records into books table")
        
        return inserted_count
        
    except Exception as e:
        logger.error(f"Error inserting book data: {e}")
        raise
    finally:
        if conn:
            cursor.close()
            conn.close()

def get_books_count():
    """
    Get the total count of books in the database
    Returns:
        Total number of books in the database
    """
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM books")
        count = cursor.fetchone()[0]
        
        logger.info(f"Total books in database: {count}")
        return count
        
    except Exception as e:
        logger.error(f"Error getting books count: {e}")
        raise
    finally:
        if conn:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    # Test database operations
    try:
        create_books_table()
        count = get_books_count()
        print(f"Current books count: {count}")
    except Exception as e:
        print(f"Error: {e}")