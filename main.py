from dotenv import load_dotenv
import os
import bank_branch_management
import account_management
import customer_management
import employee_teller_management

# Allows the use of environment variables if desired
load_dotenv()

response = None
# Creating a bank object to ensure database is working properly
print("Hello, welcome to the Unified Banking Database\n")
while (response != 'quit'):
    print("\nSelect the operation you want below by typing the number:")
    # CRUD for bank and branch
    print("1: Bank and branch management")

    # CRUD for customers
    print("2: Customer management")

    # CRUD for accounts, loans and transactions
    print("3: Account and loan management")

    # CRUD for employees and tellers
    print("4: Employee management")
    print("type 'quit' to quit")
    response = input('Enter your operation: ')

    if response == '1':
        bank_branch_management.bank_menu()
    elif response == '2':
        customer_management.customer_menu()
    elif response == '3':
        account_management.account_menu()
    elif response == '4':
        employee_teller_management.employee_menu()





