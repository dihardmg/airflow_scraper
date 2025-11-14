from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
import logging

# Import our custom modules
from book_scraper import scrape_books
from database_operations import create_books_table, insert_books_data, get_books_count

# Configure logging
logger = logging.getLogger(__name__)

# Default arguments for the DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Create the DAG instance
dag = DAG(
    'books_scraping_dag',
    default_args=default_args,
    description='Scrape books from books.toscrape.com with dynamic pagination and store in database',
    schedule_interval='0 17 * * *',  # Run every day at 5 PM (17:00)
    catchup=False,
    tags=['scraping', 'books', 'pagination'],
)

def create_table():
    """
    Task to create the books table if it doesn't exist
    """
    try:
        create_books_table()
        logger.info("Books table created successfully")
    except Exception as e:
        logger.error(f"Failed to create books table: {e}")
        raise

def scrape_books_task():
    """
    Task to scrape books data from the website
    """
    try:
        books_df = scrape_books()
        if books_df.empty:
            logger.warning("No books data scraped")
            return None
        logger.info(f"Successfully scraped {len(books_df)} books")
        return books_df
    except Exception as e:
        logger.error(f"Failed to scrape books: {e}")
        raise

def insert_books_data_task(**context):
    """
    Task to insert scraped books data into the database
    """
    try:
        # Get the scraped data from the previous task
        ti = context['ti']
        books_df = ti.xcom_pull(task_ids='scrape_books_task')
        
        if books_df is None or books_df.empty:
            logger.warning("No books data to insert")
            return 0
        
        inserted_count = insert_books_data(books_df)
        logger.info(f"Inserted {inserted_count} new books into the database")
        return inserted_count
    except Exception as e:
        logger.error(f"Failed to insert books data: {e}")
        raise

def log_books_count():
    """
    Task to log the total number of books in the database
    """
    try:
        count = get_books_count()
        logger.info(f"Total books in database: {count}")
        return count
    except Exception as e:
        logger.error(f"Failed to get books count: {e}")
        raise

# Define the tasks
create_table_task = PythonOperator(
    task_id='create_books_table',
    python_callable=create_table,
    dag=dag,
)

scrape_task = PythonOperator(
    task_id='scrape_books_task',
    python_callable=scrape_books_task,
    dag=dag,
)

insert_data_task = PythonOperator(
    task_id='insert_books_data_task',
    python_callable=insert_books_data_task,
    dag=dag,
)

log_count_task = PythonOperator(
    task_id='log_books_count',
    python_callable=log_books_count,
    dag=dag,
)

# Define the task dependencies
create_table_task >> scrape_task >> insert_data_task >> log_count_task