import pandas as pd
from celery import shared_task
from api.models import Customer, Loan

@shared_task
def ingest_data_task():
    try:
        customer_df = pd.read_excel('customer_data.xlsx')
        for index, row in customer_df.iterrows():
            Customer.objects.update_or_create(
                customer_id=row['Customer ID'],
                defaults={
                    'first_name': row['First Name'],
                    'last_name': row['Last Name'],
                    'age': row['Age'],
                    'phone_number': row['Phone Number'],
                    'monthly_income': row['Monthly Salary'],
                    'approved_limit': row['Approved Limit'],
                    'current_debt': row.get('Current Debt', 0)
                }
            )

        print("Successfully ingested customer data")

        loan_df = pd.read_excel('loan_data.xlsx')
        for index, row in loan_df.iterrows():
            try:
                customer = Customer.objects.get(customer_id=row['Customer ID'])
                Loan.objects.update_or_create(
                    loan_id=row['Loan ID'],
                    defaults={
                        'customer': customer,
                        'loan_amount': row['Loan Amount'],
                        'tenure': row['Tenure'],
                        'interest_rate': row['Interest Rate'],
                        'monthly_installment': row['Monthly payment'],
                        'emis_paid_on_time': row['EMIs paid on Time'],
                        'start_date': row['Date of Approval'],
                        'end_date': row['End Date']
                    }
                )
            except Customer.DoesNotExist:
                print(f"Customer {row['Customer ID']} not found for loan {row['Loan ID']}")

        print("Successfully ingested loan data")

    except Exception as e:
        print(f"Error ingesting data: {e}")
