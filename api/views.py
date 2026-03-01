from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer
from django.db.models import Sum

def calculate_approved_limit(monthly_salary):
    limit = 36 * monthly_salary
    return round(limit / 100000.0) * 100000

@api_view(['POST'])
def register_customer(request):
    data = request.data
    try:
        monthly_income = data.get('monthly_income')
        if not monthly_income:
            return Response({'error': 'monthly_income is required'}, status=status.HTTP_400_BAD_REQUEST)

        approved_limit = calculate_approved_limit(monthly_income)
        
        customer = Customer.objects.create(
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            age=data.get('age'),
            monthly_income=monthly_income,
            phone_number=data.get('phone_number'),
            approved_limit=approved_limit
        )

        return Response({
            'customer_id': customer.customer_id,
            'name': f"{customer.first_name} {customer.last_name}",
            'age': customer.age,
            'monthly_income': customer.monthly_income,
            'approved_limit': customer.approved_limit,
            'phone_number': customer.phone_number
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def check_eligibility(request):
    customer_id = request.data.get('customer_id')
    loan_amount = request.data.get('loan_amount')
    interest_rate = request.data.get('interest_rate')
    tenure = request.data.get('tenure')

    try:
        customer = Customer.objects.get(pk=customer_id)
        loans = Loan.objects.filter(customer=customer)
        
        credit_score = 100 # Default starting point
        
        total_loans = loans.count()
        if total_loans > 0:
             credit_score -= (loans.filter(emis_paid_on_time=0).count() * 10) # arbitrary penalty
        
        current_loans_sum = sum(loan.loan_amount for loan in loans if loan.emis_paid_on_time < loan.tenure) # proxy for current loan sum
        if current_loans_sum > customer.approved_limit:
            credit_score = 0
            
        approval = False
        corrected_interest_rate = interest_rate
        
        if credit_score > 50:
            approval = True
        elif 50 >= credit_score > 30:
            approval = True
            corrected_interest_rate = max(12.0, interest_rate)
        elif 30 >= credit_score > 10:
            approval = True
            corrected_interest_rate = max(16.0, interest_rate)
        else: # <= 10
            approval = False

        monthly_installment = 0
        if approval:
             r = corrected_interest_rate / 12 / 100
             monthly_installment = loan_amount * r * ((1 + r) ** tenure) / (((1 + r) ** tenure) - 1)
             
             sum_current_emis = loans.aggregate(Sum('monthly_installment'))['monthly_installment__sum'] or 0
             if (sum_current_emis + monthly_installment) > 0.5 * customer.monthly_income:
                 approval = False
                 monthly_installment = 0
                 
        return Response({
            'customer_id': customer_id,
            'approval': approval,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_interest_rate,
            'tenure': tenure,
            'monthly_installment': round(monthly_installment, 2)
        })

    except Customer.DoesNotExist:
        return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

from datetime import date
from dateutil.relativedelta import relativedelta

@api_view(['POST'])
def create_loan(request):
    customer_id = request.data.get('customer_id')
    loan_amount = request.data.get('loan_amount')
    interest_rate = request.data.get('interest_rate')
    tenure = request.data.get('tenure')

    try:
        customer = Customer.objects.get(pk=customer_id)
        loans = Loan.objects.filter(customer=customer)
        
        credit_score = 100
        if loans.count() > 0:
            credit_score -= (loans.filter(emis_paid_on_time=0).count() * 10)
        
        current_loans_sum = sum(loan.loan_amount for loan in loans if loan.emis_paid_on_time < loan.tenure)
        if current_loans_sum > customer.approved_limit:
            credit_score = 0
            
        approval = False
        corrected_interest_rate = interest_rate
        
        if credit_score > 50:
            approval = True
        elif 50 >= credit_score > 30:
            approval = True
            corrected_interest_rate = max(12.0, interest_rate)
        elif 30 >= credit_score > 10:
            approval = True
            corrected_interest_rate = max(16.0, interest_rate)
            
        monthly_installment = 0
        if approval:
             r = corrected_interest_rate / 12 / 100
             monthly_installment = loan_amount * r * ((1 + r) ** tenure) / (((1 + r) ** tenure) - 1)
             
             sum_current_emis = loans.aggregate(Sum('monthly_installment'))['monthly_installment__sum'] or 0
             if (sum_current_emis + monthly_installment) > 0.5 * customer.monthly_income:
                 approval = False
        
        if not approval:
            return Response({
                'loan_id': None,
                'customer_id': customer_id,
                'loan_approved': False,
                'message': 'Loan not approved based on credit score or EMI limit',
                'monthly_installment': 0
            })
            
        start_date = date.today()
        end_date = start_date + relativedelta(months=tenure)
        
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=loan_amount,
            tenure=tenure,
            interest_rate=corrected_interest_rate,
            monthly_installment=monthly_installment,
            start_date=start_date,
            end_date=end_date
        )
        
        return Response({
            'loan_id': loan.loan_id,
            'customer_id': customer.customer_id,
            'loan_approved': True,
            'message': 'Loan approved successfully',
            'monthly_installment': round(monthly_installment, 2)
        })

    except Customer.DoesNotExist:
        return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def view_loan(request, loan_id):
    try:
        loan = Loan.objects.get(pk=loan_id)
        customer = loan.customer
        
        return Response({
            'loan_id': loan.loan_id,
            'customer': {
                'id': customer.customer_id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'phone_number': customer.phone_number,
                'age': customer.age
            },
            'loan_amount': loan.loan_amount,
            'interest_rate': loan.interest_rate,
            'monthly_installment': round(loan.monthly_installment, 2),
            'tenure': loan.tenure
        })
    except Loan.DoesNotExist:
        return Response({'error': 'Loan not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def view_loans_by_customer(request, customer_id):
    try:
        customer = Customer.objects.get(pk=customer_id)
        loans = Loan.objects.filter(customer=customer)
        
        loan_list = []
        for loan in loans:
            repayments_left = loan.tenure - loan.emis_paid_on_time
            if repayments_left < 0:
                repayments_left = 0
                
            loan_list.append({
                'loan_id': loan.loan_id,
                'loan_amount': loan.loan_amount,
                'interest_rate': loan.interest_rate,
                'monthly_installment': round(loan.monthly_installment, 2),
                'repayments_left': repayments_left
            })
            
        return Response(loan_list)
        
    except Customer.DoesNotExist:
         return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

