import psycopg
from dotenv import load_dotenv
import os

# Function that displays the menu for account management and allows the user to do operations
#
def account_menu():
    response = None

    print("\nAccount Management Menu:\n")
    while response != 'quit':
        print("\nSelect the operation you want below by typing the number, followed by 'ENTER': ")
        
        print("1: Open an account")

        print("2: Close an account")

        print("3: Make a deposit")

        print("4: Make a withdraw")

        print("5: Transfer funds")

        print("6: Transaction History")

        print('7: Loan Management')
        print("type 'quit' to quit")
        response = input('Enter your operation: ')


        
        if response == '1':
            print("\nChoose account type: ")
            print("1: Checking")

            print("2: Savings")
            print("type 'quit' to quit")
            response = input("Enter account type: ")

            if response == '1':
                open_checking()
            elif response == '2':
                open_savings()
            
        elif response == '2':
            close_account()
        elif response == '3':
            make_deposit()
        elif response == '4':
            make_withdraw()
        elif response == '5':
            transfer_funds()
        elif response == '6':
            transaction_history()
        elif response == '7':
            loan_management()


                
# Function used to add a new checking account to the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def open_checking():
    acct_type = "chk"
    acct_id = input("Enter a unique int ID number for the account: ")
    acct_cust = input("Enter the SSN of the customer (ex. 123456789): ")
    acct_bal = float(input("Enter the amount you wish to deposit into the new account: "))
    acct_bank = input("Enter the ID of the bank the account is being opened at: ")

    if len(str(acct_cust)) > 9 or len(str(acct_cust)) < 9:
        print("Error: invalid length for SSN\n")
    else:
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            cursor = conn.cursor()
            statement = 'INSERT INTO Account(account_id, account_customer, account_type, account_balance, account_bank) VALUES (%s, %s, %s, %s, %s)'
            cursor.execute(statement,(acct_id, acct_cust, acct_type, acct_bal, acct_bank))
            conn.commit()
            print("\nSuccessfully added checking account to database.")
        except (Exception, psycopg.DatabaseError) as error:
            print('\nError adding to the database:', error)
            conn.rollback()
    conn.close()

# Function used to add a new savings account to the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def open_savings():
    acct_type = "svg"
    acct_id = input("Enter a unique int ID number for the account: ")
    acct_cust = input("Enter the SSN of the customer (ex. 123456789): ")
    acct_bal = float(input("Enter the amount you wish to deposit into the new account: "))
    acct_bank = input("Enter the ID of the bank the account is being opened at: ")

    if len(acct_cust) > 9 or len(acct_cust) < 9:
        print("Error: invalid length for SSN\n")
    else:
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            cursor = conn.cursor()
            statement = 'INSERT INTO Account(account_id, account_customer, account_type, account_balance, account_bank) VALUES (%s, %s, %s, %s, %s)'
            cursor.execute(statement,(acct_id, acct_cust, acct_type, acct_bal, acct_bank))
            conn.commit()
            print("\nSuccessfully added savings account to database.")
        except (Exception, psycopg.DatabaseError) as error:
            print('\nError adding to the database:', error)
            conn.rollback()
    conn.close()


# Function that removes an account from the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def close_account():
    acct_id = input("Enter the ID number for the account: ")
    
    try:
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                    password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        cursor = conn.cursor()
        cursor.execute('SELECT account_balance FROM account WHERE account_id = %s', (acct_id,))
        acct_bal = cursor.fetchone()

        if acct_bal[0] != 0:
            raise ValueError(f"Cannot close account. Balance must be 0 but is {acct_bal[0]}.")
        cursor.execute('DELETE FROM transaction WHERE transaction_account = %s', (acct_id,))
        statement = 'DELETE FROM account WHERE account_id = %s AND account_balance = 0'
        cursor.execute(statement, (acct_id,))
        conn.commit()
        print("\nSuccessfully removed account from database.")
    except (Exception, psycopg.DatabaseError) as error:
        print('\nError removing from the database:', error)
        conn.rollback()
    conn.close()

# Function that adds an amount to the current balance of an account. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def make_deposit():
    acct_id = input("Enter the ID number for the account: ")
    branch_id = int(input("Enter the branch id where the account is held: "))
    amt_deposit = float(input("Enter the amount you wish to deposit to the existing account: "))

    try:
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                    password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        cursor = conn.cursor()
        cursor.execute('SELECT account_id FROM account WHERE account_id = %s',(acct_id,))
        check_id = cursor.fetchone()
        cursor.execute('SELECT account_customer FROM account WHERE account_id = %s', (acct_id,))
        deposit_cust = cursor.fetchone()
        if acct_id != str(check_id[0]):
            raise LookupError("The account id does not exist in the database.")
        if amt_deposit < 0:
            raise ValueError("The deposit amount cannot be a negative number.")
        statement = 'UPDATE account SET account_balance = account_balance + %s WHERE account_id = %s'
        cursor.execute(statement, (amt_deposit, acct_id))
        log_transaction(conn, 'dep', amt_deposit, deposit_cust[0], acct_id, branch_id)
        conn.commit()
        print("\nSuccessfully added deposit into account.")
    except (Exception, psycopg.DatabaseError) as error:
        print('\nError adding deposit to the database:', error)
        conn.rollback()
    conn.close()

# Function that subtracts an amount to the current balance of an account. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def make_withdraw():
    acct_id = input("Enter the ID number for the account: ")
    branch_id = int(input("Enter the branch id where the account is held: "))
    amt_withdraw = float(input("Enter the amount you wish to withdraw: "))

    try:
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                    password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        cursor = conn.cursor()
        cursor.execute('SELECT account_balance FROM account WHERE account_id = %s', (acct_id,))
        acct_bal = cursor.fetchone()
        cursor.execute('SELECT account_customer FROM account WHERE account_id = %s', (acct_id,))
        withdraw_cust = cursor.fetchone()
        if acct_bal is None:
            raise LookupError("ID does not exist in the database.")
        if amt_withdraw > acct_bal[0]:
            raise ValueError("You do not have sufficient funds to withdraw that amount.")
        statement = 'UPDATE account SET account_balance = account_balance - %s WHERE account_id = %s'
        cursor.execute(statement, (amt_withdraw, acct_id))
        log_transaction(conn, 'wit', amt_withdraw, withdraw_cust[0], acct_id, branch_id)
        conn.commit()
        print("\nSuccessfully withdrew from account.")
    except (Exception, psycopg.DatabaseError) as error:
        print('\nError subtracting withdraw from the database:', error)
        conn.rollback()
    conn.close()

# Function that transfers funds between two accounts. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def transfer_funds():
    acct_id1 = input("Enter the id of the sender account: ")
    branch_id1 = input("Enter the id of the branch the sender account is held: ")
    acct_id2 = input("Enter the id of the receiver account: ")
    transfer_amt = float(input("Enter the amount you wish to transfer: "))
    try: 
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                    password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        cursor = conn.cursor()
        cursor.execute("SELECT account_balance FROM account WHERE account_id = %s",(acct_id1,))
        sender_bal = cursor.fetchone()
        cursor.execute("SELECT account_customer FROM account WHERE account_id = %s", (acct_id1,))
        trans_cust1 = cursor.fetchone()
        cursor.execute("SELECT account_customer FROM account WHERE account_id = %s", (acct_id2,))
        trans_cust2 = cursor.fetchone()
        if sender_bal is None:
            raise LookupError("The sender account does not exist.")
        elif sender_bal[0] < transfer_amt:
            raise ValueError("Insufficient funds in sender account.")
        cursor.execute('SELECT account_id FROM account WHERE account_id = %s',(acct_id2,))
        receiver_exists = cursor.fetchone()
        if receiver_exists is None:
            raise LookupError("The receiver account does not exist.") 
        cursor.execute('UPDATE account SET account_balance = account_balance - %s WHERE account_id = %s',(transfer_amt,acct_id1))
        cursor.execute('UPDATE account SET account_balance = account_balance + %s WHERE account_id = %s',(transfer_amt,acct_id2))
        log_transaction(conn, 'tro', transfer_amt, trans_cust1[0], acct_id1, branch_id1)
        log_transaction(conn, 'tri', transfer_amt, trans_cust2[0], acct_id2, branch_id1)
        conn.commit()
        print("\nSuccessfully transferred funds between accounts.")
    except (Exception, psycopg.DatabaseError) as error:
        print("\nError transferring funds between accounts:", error)
        conn.rollback()
    conn.close()

# Function used to log a transaction and add it to the database
def log_transaction(conn, trans_type, trans_amt, trans_cust, trans_acct, trans_branch):
    cursor = conn.cursor()
    statement = 'INSERT INTO Transaction(transaction_type, transaction_amount, transaction_customer, transaction_account, transaction_branch) VALUES (%s, %s, %s, %s, %s)'
    cursor.execute(statement, (trans_type, trans_amt, trans_cust, trans_acct, trans_branch))

# Function to print out the transaction history of an account. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def transaction_history():
    bank_id = input("Enter the bank id: ")
    branch_id = input("Enter the branch id of the account: ")
    acct_id = input("Enter the account id: ")

    try:
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                    password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        cursor = conn.cursor()
        statement = 'SELECT Transaction.* FROM Transaction, Customer, Account, Bank, Branch WHERE Transaction.transaction_customer = Customer.customer_ssn AND Customer.customer_ssn = Account.account_customer AND Transaction.transaction_account = Account.account_id AND Account.account_bank = Bank.bank_id AND Bank.bank_id = Branch.bank_id AND Bank.bank_id = %s AND Account.account_id = %s AND Branch.branch_id = %s'
        cursor.execute(statement, (bank_id, acct_id, branch_id))
        results = cursor.fetchall()
        print("\nTransaction History:")
        print("\nType | Amount | Customer SSN | Account ID | Transaction ID | Branch ID")
        print("----------------------------------------------------------------------\n")
        if not results:
            print("No transactions found.")
        for row in results:
            print(row[0], " | ", row[1], " | ", row[2], "  | ", row[3], "        |  ", row[4], "      |  ", row[5])
    except (Exception, psycopg.DatabaseError) as error:
        print("\nError accessing transaction history: ", error)
        conn.rollback()

# Print out the loan management menu.
def loan_management():
    response = None

    print("\nLoan Management Menu:\n")

    while response != 'quit':
        print("\nSelect the operation you want below by typing the number, followed by 'ENTER': ")

        print("1: Borrow a Loan")

        print("2: Pay a loan")

        print("type 'quit' to quit")
        response = input("Enter your operation: ")

        if response == '1':
            add_loan()
        elif response == '2':
            pay_loan()

# Add a loan to the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def add_loan():
    loan_id = input("Enter a unique id for account taking out the loan: ")
    loan_cust = input("Enter the SSN of the customer taking out the loan: ")
    loan_bal = int(input("Enter the amount borrowed: "))
    loan_int = float(input("Enter the interest (0.0 - 0.99): "))
    loan_term = int(input("Enter the loan term in years: "))
    loan_bank = input("Enter the id of the bank you want to borrow your loan from: ")
    loan_branch = input("Enter the id of the branch you want to borrow the loan from: ")

    

    if loan_int < 0 or loan_int >= 1:
        print("Error adding loan to database: Invalid loan interest rate\n")
    else:
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                        password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            cursor = conn.cursor()
            cursor.execute('SELECT bank_id FROM branch WHERE branch_id = %s', (loan_branch,))
            branch_bank = cursor.fetchone()
            cursor.execute('SELECT bank_id FROM bank WHERE bank_id = %s', (loan_bank,))
            bank_id = cursor.fetchone()
            if ((branch_bank is not None) and (bank_id is not None) and (branch_bank[0] == bank_id[0])):
                cursor.execute('INSERT INTO Account(account_id, account_customer, account_type, account_balance, account_bank) VALUES (%s, %s, %s, %s, %s)', (loan_id, loan_cust, "lon", loan_bal, loan_bank))
                statement = 'INSERT INTO Loan(loan_id, monthly_payment, loan_balance, loan_interest, loan_term) VALUES (%s, 0, %s, %s, %s)'
                cursor.execute(statement, (loan_id, loan_bal, loan_int, loan_term))
                cursor.execute('UPDATE loan SET monthly_payment = (loan_balance * ((loan_interest / 12) * POWER(1 + (loan_interest / 12), loan_term * 12)) / (POWER(1 + (loan_interest / 12), loan_term * 12) - 1)) WHERE loan_id = %s', (loan_id,))
                log_transaction(conn, 'brw', loan_bal, loan_cust, loan_id, loan_branch)
                conn.commit()
                print('Successfully added loan to database.')
            else:
                conn.rollback()
                print('\nError adding to the database: the branch/bank does not exist or the branch_bank doesn\'t match the employee bank')

        except (Exception, psycopg.DatabaseError) as error:
            print("\nError adding loan to database: ", error)
            conn.rollback()
        conn.close

# Operations to pay a loan. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def pay_loan():
    loan_id = input("Enter the ID number for the loan: ")
    pay_amt = float(input("Enter the amount you wish to pay: "))
    loan_branch = int(input("Enter the branch you will pay the loan at: "))

    try:
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                    password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        cursor = conn.cursor()
        cursor.execute('SELECT loan_balance FROM loan WHERE loan_id = %s', (loan_id,))
        loan_bal = cursor.fetchone()
        cursor.execute('SELECT monthly_payment FROM loan WHERE loan_id = %s', (loan_id,))
        min_pay = cursor.fetchone()
        if loan_bal is None:
            raise LookupError("ID does not exist in the database.")
        if pay_amt > loan_bal[0]:
            raise ValueError("You cannot pay more than the balance")
        elif pay_amt < min_pay[0]:
            raise ValueError("You have to pay at least ", min_pay)
        statement = 'UPDATE loan SET loan_balance = loan_balance - %s WHERE loan_id = %s'
        cursor.execute(statement, (pay_amt, loan_id))
        cursor.execute('UPDATE account SET account_balance = account_balance - %s WHERE account_id = %s', (pay_amt,loan_id))
        cursor.execute('SELECT account_customer FROM account WHERE account_id = %s', (loan_id,))
        loan_cust = cursor.fetchone()
        cursor.execute('SELECT bank_id FROM branch WHERE branch_id = %s', (loan_branch,))
        branch_bank = cursor.fetchone()
        cursor.execute('SELECT account_bank FROM account WHERE account_id = %s', (loan_id,))
        loan_bank = cursor.fetchone()
        if ((branch_bank is not None) and (loan_bank is not None) and (branch_bank[0] == loan_bank[0])):
            log_transaction(conn, 'pay', pay_amt, loan_cust[0], loan_id, loan_branch)
            cursor.execute('SELECT loan_balance FROM loan WHERE loan_id = %s', (loan_id,))
            loan_bal = cursor.fetchone()
            if loan_bal[0] == 0:
                cursor.execute('DELETE FROM loan WHERE loan_id = %s', (loan_id,))
                cursor.execute('DELETE FROM transaction WHERE transaction_account = %s', (loan_id,))
                cursor.execute('DELETE FROM account WHERE account_id = %s', (loan_id,))
                print("Congratulations!! You are now out of debt :)")
            conn.commit()
            print("\nSuccessfully made payment.")
        else:
            conn.rollback()
            print('\nError adding to the database: the branch/bank does not exist or the branch_bank doesn\'t match the employee bank')

    except (Exception, psycopg.DatabaseError) as error:
        print('\nError subtracting payment from the database:', error)
        conn.rollback()
    conn.close()
     
