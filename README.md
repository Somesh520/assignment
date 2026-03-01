# Crystal Shuttle Credit Approval System

This project is a Django-based Credit Approval System that handles customer registration, loan eligibility checks, loan creation, and viewing loan details. It uses PostgreSQL as the database and Celery + Redis for asynchronous background tasks such as data ingestion.

## Setup Instructions

### 1. Prerequisites
- Docker and Docker Compose installed on your system.

### 2. Start the Backend
Start the PostgreSQL database, Redis broker, Django web server, and Celery worker using Docker Compose:

```bash
docker-compose up -d --build
```

### 3. Data Ingestion
The system requires initial data to be loaded from `customer_data.xlsx` and `loan_data.xlsx`. This is handled via a background Celery task.

Run the custom management command to trigger the ingestion:

```bash
docker-compose exec web python manage.py ingest_data
```

You can view the progress of the ingestion in the Celery logs:

```bash
docker-compose logs celery -f
```

## API Endpoints

A Postman collection (`postman_collection.json`) is included in the root directory for easy testing. Alternatively, you can run the `test_apis.py` script locally:
```bash
python test_apis.py
```

### 1. Register Customer
- **URL**: `/register`
- **Method**: `POST`
- **Payload**:
  ```json
  {
      "first_name": "John",
      "last_name": "Doe",
      "age": 30,
      "monthly_income": 50000,
      "phone_number": "9876543210"
  }
  ```
- **Description**: Registers a new customer and calculates their approved credit limit (36 * monthly income, rounded).

### 2. Check Eligibility
- **URL**: `/check-eligibility`
- **Method**: `POST`
- **Payload**:
  ```json
  {
      "customer_id": 1,
      "loan_amount": 100000,
      "interest_rate": 10,
      "tenure": 12
  }
  ```
- **Description**: Checks if a customer is eligible for a loan based on their credit score and current EMIs. Returns the approval status, corrected interest rate, and calculated monthly installment.

### 3. Create Loan
- **URL**: `/create-loan`
- **Method**: `POST`
- **Payload**:
  ```json
  {
      "customer_id": 1,
      "loan_amount": 100000,
      "interest_rate": 10,
      "tenure": 12
  }
  ```
- **Description**: Re-evaluates eligibility and, if approved, creates a new loan for the customer.

### 4. View Loan
- **URL**: `/view-loan/<loan_id>`
- **Method**: `GET`
- **Description**: Returns the specific details of a loan and its associated customer.

### 5. View Loans by Customer
- **URL**: `/view-loans/<customer_id>`
- **Method**: `GET`
- **Description**: Returns a list of all current loans for a given customer.
# assignment
