import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_result(name, res):
    print(f"--- {name} ---")
    print(f"Status: {res.status_code}")
    print(json.dumps(res.json(), indent=2))
    print()

def test_apis():
    # Use an existing customer from the ingested data
    customer_id = 1

    # 2. Check Eligibility
    res2 = requests.post(f"{BASE_URL}/check-eligibility", json={
        "customer_id": customer_id,
        "loan_amount": 200000,
        "interest_rate": 11,
        "tenure": 24
    })
    print_result("Check Eligibility", res2)

    time.sleep(1)

    # 3. Create Loan
    res3 = requests.post(f"{BASE_URL}/create-loan", json={
        "customer_id": customer_id,
        "loan_amount": 200000,
        "interest_rate": 11,
        "tenure": 24
    })
    print_result("Create Loan", res3)
    
    loan_id = res3.json().get('loan_id')

    time.sleep(1)

    # 4. View Loan
    if loan_id:
        res4 = requests.get(f"{BASE_URL}/view-loan/{loan_id}")
        print_result(f"View Loan ({loan_id})", res4)

    time.sleep(1)

    # 5. View Loans by Customer
    res5 = requests.get(f"{BASE_URL}/view-loans/{customer_id}")
    print_result(f"View Loans by Customer ({customer_id})", res5)


if __name__ == "__main__":
    test_apis()
