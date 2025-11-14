# Books Scraping Project - Complete Documentation

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Installation and Setup](#installation-and-setup)
4. [Project Structure](#project-structure)
5. [Components](#components)
6. [Data Model](#data-model)
7. [Usage](#usage)
8. [Monitoring and Maintenance](#monitoring-and-maintenance)
9. [Troubleshooting](#troubleshooting)
10. [Customization](#customization)
11. [API Reference](#api-reference)

## Project Overview

This project implements a comprehensive web scraping solution for extracting book data from http://books.toscrape.com, a website specifically designed for web scraping practice. The scraped data is stored in a PostgreSQL database and managed through Apache Airflow for automated scheduling and monitoring.

### Project Screenshots

#### Airflow DAG Overview
![Airflow DAG](img/1.png)

#### Scraped Data in Database
![Database Data](img/2.png)

#### Task Execution Status
![Task Status](img/3.png)

#### Data Visualization
![Data Visualization](img/4.png)

### Key Features

- **Automated Data Extraction**: Scrapes book information including title, price, rating, and URL
- **Scheduled Execution**: Runs automatically every day at 5:00 PM (17:00)
- **Data Storage**: Stores scraped data in a structured PostgreSQL database
- **Error Handling**: Implements comprehensive error handling and logging
- **Data Deduplication**: Prevents duplicate entries based on book URLs
- **Monitoring**: Provides detailed logging and monitoring through Airflow UI

### Technical Stack

- **Orchestration**: Apache Airflow 2.7.2
- **Database**: PostgreSQL 13
- **Message Broker**: Redis
- **Web Scraping**: Python with Requests and BeautifulSoup4
- **Data Processing**: Pandas 2.0.3
- **Containerization**: Docker and Docker Compose
- **Database Connector**: psycopg2-binary 2.9.7

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Airflow DAG   │    │   Web Scraper    │    │   PostgreSQL    │
│                 │    │                  │    │                 │
│ ┌─────────────┐ │    │ ┌──────────────┐ │    │ ┌─────────────┐ │
│ │   Scheduler │ │    │ │   Requests    │ │    │ │    Books    │ │
│ │             │ │    │ │              │ │    │ │    Table    │ │
│ └─────────────┘ │    │ └──────────────┘ │    │ └─────────────┘ │
│                 │    │                  │    │                 │
│ ┌─────────────┐ │    │ ┌──────────────┐ │    │                 │
│ │   Worker    │ └────┤ │ BeautifulSoup │ └────┤                 │
│ │             │ │    │ │              │ │    │                 │
│ └─────────────┘ │    │ └──────────────┘ │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌──────────────────┐
                    │ books.toscrape.com│
                    │   (Target Site)   │
                    └──────────────────┘
```

## Installation and Setup

### Prerequisites

Before installing this project, ensure you have the following installed:

- Docker (version 20.10 or later)
- Docker Compose (version 1.29 or later)
- Git (for version control)
- At least 4GB of available RAM
- 10GB of available disk space

### Installation Steps

1. **Clone or Download the Project**
   ```bash
   git clone https://github.com/dihardmg/airflow_scraper.git
   cd airflow_scraper
   ```

2. **Environment Configuration**
   
   Copy the example environment file and configure as needed:
   ```bash
   cp .env.example .env
   ```
   
   The project includes a pre-configured `.env` file with the following settings:
   ```bash
   # Airflow Core Configuration
   AIRFLOW__CORE__EXECUTOR=CeleryExecutor
   AIRFLOW__CORE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@postgres:5432/airflow
   AIRFLOW__CORE__FERNET_KEY=Z1VqR3JyV0x4TmFQdE9yS1hMdm5kY3h2WlNsaGRtVjA=
   AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION=true
   AIRFLOW__CORE__LOAD_EXAMPLES=false
   
   # Airflow Webserver Configuration
   AIRFLOW__WEBSERVER__SECRET_KEY=secret_key_for_webserver_session
   
   # Airflow Celery Configuration
   AIRFLOW__CELERY__BROKER_URL=redis://redis:6379/0
   AIRFLOW__CELERY__RESULT_BACKEND=db+postgresql://airflow:airflow@postgres:5432/airflow
   
   # PostgreSQL Configuration
   POSTGRES_USER=airflow
   POSTGRES_PASSWORD=airflow
   POSTGRES_DB=airflow
   
   # Airflow UID
   AIRFLOW_UID=50000
   ```

3. **Start the Services**
   ```bash
   docker-compose up -d
   ```

4. **Verify Installation**
   ```bash
   docker-compose ps
   ```
   All services should show as "healthy" after a few minutes.

5. **Access the Airflow Web Interface**
   - URL: http://localhost:8080
   - Username: admin
   - Password: admin

## Project Structure

```
airflow-project/
├── dags/                              # Airflow DAGs directory
│   ├── book_scraper.py               # Web scraping module
│   ├── database_operations.py        # Database operations
│   └── books_scraping_dag.py         # Main DAG file
├── img/                              # Screenshots and images
│   ├── 1.png                         # Airflow DAG screenshot
│   ├── 2.png                         # Database data screenshot
│   ├── 3.png                         # Task status screenshot
│   └── 4.png                         # Data visualization screenshot
├── plugins/                           # Airflow plugins (empty)
├── docker-compose.yml                 # Docker Compose configuration
├── .env.example                      # Environment variables template
├── .gitignore                         # Git ignore file
├── requirements.txt                   # Python dependencies
└── README.md                         # Project documentation
```

## Components

### 1. Web Scraper (`dags/book_scraper.py`)

This module handles the extraction of book data from the target website.

#### Key Functions

- `scrape_books()`: Main scraping function that extracts book data
- Returns a pandas DataFrame with the following columns:
  - `title`: Book title (string)
  - `price`: Book price (float)
  - `rating`: Book rating (integer, 1-5)
  - `url`: Book detail page URL (string)
  - `scraped_at`: Timestamp of scraping (datetime)

#### Error Handling

- Network connection errors
- HTML parsing errors
- Data extraction errors
- Comprehensive logging for debugging

### 2. Database Operations (`dags/database_operations.py`)

This module manages all database interactions using PostgreSQL.

#### Key Functions

- `create_books_table()`: Creates the books table if it doesn't exist
- `insert_books_data()`: Inserts scraped data with deduplication
- `get_books_count()`: Returns total count of books in database

#### Database Schema

```sql
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    url VARCHAR(500) NOT NULL UNIQUE,
    scraped_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3. Airflow DAG (`dags/books_scraping_dag.py`)

This is the main orchestration file that defines the workflow.

#### DAG Configuration

- **DAG ID**: `books_scraping_dag`
- **Schedule**: Daily at 5:00 PM (17:00)
- **Retry Policy**: 1 retry with 5-minute delay
- **Catchup**: Disabled (prevents backfilling)

#### Task Flow

1. **Create Table Task**: Ensures the books table exists
2. **Scrape Books Task**: Extracts data from the website
3. **Insert Data Task**: Stores data in the database
4. **Log Count Task**: Logs the total number of books

#### Dependencies

```
create_books_table → scrape_books_task → insert_books_data_task → log_books_count
```

## Data Model

### Books Table

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | SERIAL | PRIMARY KEY | Auto-incrementing unique identifier |
| title | VARCHAR(500) | NOT NULL | Book title |
| price | DECIMAL(10,2) | NOT NULL | Book price in decimal format |
| rating | INTEGER | NOT NULL, CHECK (1-5) | Book rating from 1 to 5 |
| url | VARCHAR(500) | NOT NULL, UNIQUE | URL to book detail page |
| scraped_at | TIMESTAMP | NOT NULL | When the data was scraped |
| created_at | TIMESTAMP | DEFAULT NOW() | When the record was created |

### Data Flow

1. **Extraction**: Data is scraped from books.toscrape.com
2. **Transformation**: Rating text is converted to numerical values
3. **Loading**: Data is inserted into PostgreSQL with deduplication

## Usage

### Manual Execution

1. **Access Airflow UI**: Open http://localhost:8080
2. **Navigate to DAGs**: Click on "DAGs" in the top menu
3. **Find the DAG**: Locate "books_scraping_dag"
4. **Trigger Manually**: Click the trigger button to run immediately

### Automatic Execution

The DAG is configured to run automatically every day at 5:00 PM. No manual intervention is required once the DAG is enabled.

### Monitoring

#### Airflow UI Monitoring

- **DAG Status**: View overall DAG status and history
- **Task Instances**: Monitor individual task execution
- **Logs**: View detailed logs for each task
- **Graph View**: Visualize task dependencies

#### Database Monitoring

Connect to PostgreSQL to monitor data:

```bash
docker-compose exec postgres psql -U airflow -d airflow
```

Useful queries:
```sql
-- Count total books
SELECT COUNT(*) FROM books;

-- View recent additions
SELECT * FROM books ORDER BY created_at DESC LIMIT 10;

-- Check books by rating
SELECT rating, COUNT(*) FROM books GROUP BY rating;
```

## Monitoring and Maintenance

### Log Management

Logs are automatically managed by Airflow and stored in the `logs/` directory:

- **DAG Processing Logs**: `logs/dag_processor_manager/`
- **Scheduler Logs**: `logs/scheduler/`
- **Task Instance Logs**: `logs/scheduler/<date>/`

### Performance Monitoring

#### Key Metrics to Monitor

1. **Scraping Duration**: Time taken to extract data
2. **Database Insertion Time**: Time taken to store data
3. **Success Rate**: Percentage of successful runs
4. **Error Rate**: Frequency of failures

#### Monitoring Commands

```bash
# Check container status
docker-compose ps

# View resource usage
docker stats

# Check Airflow logs
docker-compose logs airflow-scheduler
```

### Maintenance Tasks

#### Regular Maintenance

1. **Log Cleanup**: Airflow automatically cleans old logs (configurable)
2. **Database Maintenance**: Consider running VACUUM and ANALYZE periodically
3. **Dependency Updates**: Update Python packages regularly

#### Backup Procedures

```bash
# Backup database
docker-compose exec postgres pg_dump -U airflow airflow > backup.sql

# Restore database
docker-compose exec -T postgres psql -U airflow airflow < backup.sql
```

## Troubleshooting

### Common Issues and Solutions

#### 1. DAG Not Appearing in Airflow UI

**Symptoms**: DAG not visible in the Airflow web interface

**Possible Causes**:
- Syntax errors in DAG file
- File permission issues
- Airflow not recognizing the DAG

**Solutions**:
```bash
# Check DAG syntax
docker-compose exec airflow-webserver python /opt/airflow/dags/books_scraping_dag.py

# Check file permissions
ls -la dags/

# Restart Airflow services
docker-compose restart airflow-webserver airflow-scheduler
```

#### 2. Scraping Failures

**Symptoms**: Scraper task fails with connection or parsing errors

**Possible Causes**:
- Network connectivity issues
- Website structure changes
- Rate limiting

**Solutions**:
```bash
# Test network connectivity
docker-compose exec airflow-worker curl -I http://books.toscrape.com

# Check scraper logs
docker-compose logs airflow-worker | grep -i error

# Test scraper manually
docker-compose exec airflow-worker python -c "
from dags.book_scraper import scrape_books
df = scrape_books()
print(f'Scraped {len(df)} books')
"
```

#### 3. Database Connection Issues

**Symptoms**: Tasks fail with database connection errors

**Possible Causes**:
- PostgreSQL container not running
- Connection parameters incorrect
- Database not initialized

**Solutions**:
```bash
# Check PostgreSQL status
docker-compose ps postgres

# Test database connection
docker-compose exec postgres psql -U airflow -d airflow -c "SELECT 1;"

# Check database logs
docker-compose logs postgres
```

#### 4. Memory Issues

**Symptoms**: Containers restart or become unresponsive

**Possible Causes**:
- Insufficient system memory
- Memory leaks in Python code
- Too many concurrent tasks

**Solutions**:
```bash
# Check memory usage
docker stats

# Increase system memory or add swap
# Optimize Python code for memory usage
# Limit concurrent Airflow tasks
```

### Debugging Techniques

#### 1. Enable Debug Logging

Modify the DAG to include debug logging:

```python
import logging
logging.getLogger().setLevel(logging.DEBUG)
```

#### 2. Test Components Individually

```bash
# Test scraper
docker-compose exec airflow-worker python -c "
from dags.book_scraper import scrape_books
df = scrape_books()
print(df.head())
"

# Test database operations
docker-compose exec airflow-worker python -c "
from dags.database_operations import create_books_table, get_books_count
create_books_table()
print(f'Books count: {get_books_count()}')
"
```

#### 3. Check Airflow Configuration

```bash
# View Airflow configuration
docker-compose exec airflow-webserver airflow config list
```

## Customization

### Modifying the Schedule

To change when the scraper runs, edit the `schedule_interval` in [`books_scraping_dag.py`](dags/books_scraping_dag.py:31):

```python
# Current: Daily at 5 PM
schedule_interval='0 17 * * *',

# Examples:
# Every 6 hours
schedule_interval='0 */6 * * *',

# Every Monday at 9 AM
schedule_interval='0 9 * * 1',

# Every 30 minutes
schedule_interval='*/30 * * * *',
```

### Adding New Data Fields

To extract additional information:

1. **Update the Scraper** ([`book_scraper.py`](dags/book_scraper.py:11)):

```python
# Add new field extraction
author = book.find('p', class_='author').text if book.find('p', class_='author') else 'Unknown'

# Update the books_data dictionary
books_data.append({
    'title': title,
    'price': price,
    'rating': rating,
    'url': book_url,
    'author': author,  # New field
    'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
})
```

2. **Update Database Schema** ([`database_operations.py`](dags/database_operations.py:24)):

```python
# Modify table creation
create_table_query = """
CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    url VARCHAR(500) NOT NULL UNIQUE,
    author VARCHAR(200),  # New field
    scraped_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""
```

3. **Update Data Insertion** ([`database_operations.py`](dags/database_operations.py:70)):

```python
# Update insert query
insert_query = sql.SQL("""
    INSERT INTO books (title, price, rating, url, author, scraped_at)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (url) DO NOTHING
""")

# Update records tuple
records = [
    (
        row['title'],
        float(row['price']),
        int(row['rating']),
        row['url'],
        row['author'],  # New field
        datetime.strptime(row['scraped_at'], '%Y-%m-%d %H:%M:%S')
    )
    for _, row in books_df.iterrows()
]
```

### Adding Error Notifications

To receive email notifications on failures:

1. **Configure Airflow Email Settings** in `.env`:

```bash
# Email configuration
AIRFLOW__EMAIL__EMAIL_BACKEND=airflow.utils.email.send_email_smtp
AIRFLOW__SMTP__SMTP_HOST=smtp.gmail.com
AIRFLOW__SMTP__SMTP_PORT=587
AIRFLOW__SMTP__SMTP_USER=your-email@gmail.com
AIRFLOW__SMTP__SMTP_PASSWORD=your-app-password
AIRFLOW__SMTP__SMTP_MAIL_FROM=your-email@gmail.com
```

2. **Update DAG Default Args** in [`books_scraping_dag.py`](dags/books_scraping_dag.py:16):

```python
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email': ['your-email@example.com'],  # Add email
    'email_on_failure': True,             # Enable email on failure
    'email_on_retry': True,               # Enable email on retry
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}
```

### Scaling the Solution

For larger scale scraping:

1. **Increase Worker Count** in `docker-compose.yml`:

```yaml
services:
  airflow-worker-1:
    <<: *airflow-common
    container_name: airflow-worker-1
    command: >
      bash -c "
        pip install -r /opt/airflow/requirements.txt &&
        airflow celery worker
      "
    # ... rest of configuration

  airflow-worker-2:
    <<: *airflow-common
    container_name: airflow-worker-2
    command: >
      bash -c "
        pip install -r /opt/airflow/requirements.txt &&
        airflow celery worker
      "
    # ... rest of configuration
```

2. **Implement Distributed Scraping**:

```python
# Modify scraper to handle multiple pages
def scrape_all_pages():
    all_books = []
    page = 1
    
    while True:
        url = f"http://books.toscrape.com/catalogue/page-{page}.html"
        response = requests.get(url)
        
        if response.status_code != 200:
            break
            
        # Extract books from current page
        books_df = scrape_page(url)
        all_books.append(books_df)
        
        page += 1
        
        # Be respectful to the server
        time.sleep(1)
    
    return pd.concat(all_books, ignore_index=True)
```

## API Reference

### Book Scraper Module

#### `scrape_books()`

**Description**: Extracts book data from the main page of books.toscrape.com

**Returns**: pandas.DataFrame with columns:
- `title` (str): Book title
- `price` (float): Book price
- `rating` (int): Book rating (1-5)
- `url` (str): Book detail page URL
- `scraped_at` (str): Timestamp of scraping

**Example Usage**:
```python
from dags.book_scraper import scrape_books

books_df = scrape_books()
print(f"Scraped {len(books_df)} books")
print(books_df.head())
```

### Database Operations Module

#### `create_books_table()`

**Description**: Creates the books table in PostgreSQL if it doesn't exist

**Parameters**: None

**Returns**: None

**Example Usage**:
```python
from dags.database_operations import create_books_table

create_books_table()
```

#### `insert_books_data(books_df)`

**Description**: Inserts book data into the database with deduplication

**Parameters**:
- `books_df` (pandas.DataFrame): DataFrame containing book data

**Returns**: int - Number of records inserted

**Example Usage**:
```python
from dags.database_operations import insert_books_data
from dags.book_scraper import scrape_books

books_df = scrape_books()
inserted_count = insert_books_data(books_df)
print(f"Inserted {inserted_count} new records")
```

#### `get_books_count()`

**Description**: Returns the total count of books in the database

**Parameters**: None

**Returns**: int - Total number of books

**Example Usage**:
```python
from dags.database_operations import get_books_count

count = get_books_count()
print(f"Total books: {count}")
```

### DAG Configuration

#### Schedule Expressions

The DAG uses cron expressions for scheduling:

```
# Daily at 5 PM
0 17 * * *

# Every 6 hours
0 */6 * * *

# Every Monday at 9 AM
0 9 * * 1

# Every 30 minutes
*/30 * * * *
```

#### Environment Variables

Key environment variables in `.env`:

```bash
# Database connection
AIRFLOW__CORE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@postgres:5432/airflow

# Executor type
AIRFLOW__CORE__EXECUTOR=CeleryExecutor

# Security key
AIRFLOW__CORE__FERNET_KEY=your-fernet-key-here

# PostgreSQL settings
POSTGRES_USER=airflow
POSTGRES_PASSWORD=airflow
POSTGRES_DB=airflow

# Airflow UID
AIRFLOW_UID=50000
```

## Security Considerations

### Database Security

1. **Password Management**: Change default passwords in production
2. **Network Access**: Limit database access to authorized containers only
3. **Data Encryption**: Consider encrypting sensitive data at rest

### Scraping Ethics

1. **Rate Limiting**: Implement delays between requests
2. **Respect robots.txt**: Follow website's crawling policies
3. **User-Agent**: Use appropriate user-agent strings
4. **Terms of Service**: Ensure compliance with website terms

### Airflow Security

1. **Authentication**: Configure proper authentication mechanisms
2. **Authorization**: Implement role-based access control
3. **Secrets Management**: Use Airflow's built-in secrets backend
4. **Network Security**: Restrict access to Airflow UI

## Performance Optimization

### Database Optimization

```sql
-- Create indexes for better performance
CREATE INDEX idx_books_url ON books(url);
CREATE INDEX idx_books_scraped_at ON books(scraped_at);
CREATE INDEX idx_books_rating ON books(rating);

-- Analyze table statistics
ANALYZE books;

-- Vacuum to reclaim space
VACUUM books;
```

### Scraping Optimization

1. **Connection Pooling**: Reuse HTTP connections
2. **Async Requests**: Consider using asynchronous HTTP libraries
3. **Caching**: Cache responses when appropriate
4. **Batch Processing**: Process data in batches

### Airflow Optimization

1. **Task Concurrency**: Limit concurrent task execution
2. **Resource Allocation**: Allocate appropriate CPU/memory
3. **DAG Scheduling**: Optimize DAG schedules to avoid conflicts

## Contributing Guidelines

### Code Standards

1. **PEP 8**: Follow Python style guidelines
2. **Documentation**: Include docstrings for all functions
3. **Type Hints**: Use type hints where appropriate
4. **Testing**: Write unit tests for new features

### Git Workflow

1. **Branching**: Use feature branches for new development
2. **Commits**: Write clear, descriptive commit messages
3. **Pull Requests**: Require code review before merging
4. **Testing**: Ensure all tests pass before merging

### Version Control

1. **Semantic Versioning**: Use semantic versioning for releases
2. **Changelog**: Maintain a changelog for all changes
3. **Tags**: Tag releases with version numbers
4. **Documentation**: Update documentation with changes

## License and Legal

### Project License

This project is provided for educational purposes. Please review the LICENSE file for specific licensing terms.

### Web Scraping Legal Considerations

1. **Terms of Service**: Always review and respect website terms of service
2. **robots.txt**: Follow robots.txt guidelines
3. **Rate Limiting**: Be respectful to website resources
4. **Data Usage**: Use scraped data responsibly and legally

### Disclaimer

This project is intended for educational purposes only. Users are responsible for ensuring compliance with all applicable laws and regulations when using this software.

## Support and Contact

### Getting Help

1. **Documentation**: Refer to this documentation first
2. **Issues**: Check GitHub Issues for known problems
3. **Community**: Join community forums or discussions
4. **Logs**: Review Airflow and application logs

### Reporting Issues

When reporting issues, please include:

1. **Environment Details**: OS, Docker version, etc.
2. **Error Messages**: Complete error messages and stack traces
3. **Steps to Reproduce**: Detailed steps to reproduce the issue
4. **Expected Behavior**: What you expected to happen
5. **Actual Behavior**: What actually happened

### Feature Requests

For feature requests:

1. **Use Case**: Describe the use case for the feature
2. **Proposed Solution**: Suggest how the feature should work
3. **Alternatives**: Consider alternative approaches
4. **Impact**: Discuss potential impact on existing functionality

---

*This documentation is maintained as part of the Books Scraping Project. For the most up-to-date information, please check the project repository.*