import psycopg
from dotenv import load_dotenv
import os

# Menu for bank and branch operations
#
def bank_menu():
    response = None
    while(response != 'quit'):
        print('\nSelect bank or branch operation:')
        print('1: add bank')
        print('2: list banks')
        print('3: open branch')
        print('4: close branch')
        print('5: list accounts at a bank')
        print('6: list branches')
        print("type 'quit' to exit this submenu")
        response = input("Enter here: ")

        if response == '1':
            add_bank()
        elif response == '2':
            list_banks()
        elif response == '3':
            open_branch()
        elif response == '4':
            close_branch()
        elif response == '5':
            list_accounts()
        elif response == '6':
            list_branches()
        elif response != 'quit':
            print('Invalid command.')

# Adds a bank to the database. Basic transaction syntax provided by: 
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def add_bank():
    bank_id = input('Give the bank a unique int id: ')
    bank_comp = input('Enter bank name (max 20 chars.): ')
    bank_web = input('Enter bank website (max 70 chars): ')
    if len(bank_comp) > 20 or len(bank_web) > 70:
        print('Error: invalid length for attributes')
    else:    
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            conn.autocommit = True
            cursor = conn.cursor()
            statement = 'INSERT INTO Bank(bank_id, bank_company, bank_website) VALUES (%s, %s, %s)'
            cursor.execute(statement,(bank_id, bank_comp, bank_web))
            conn.commit()
            print('\nSuccessfully added bank to database.')
        except (Exception, psycopg.DatabaseError) as error:
            print('\nError adding to the database: id already exists')
            conn.rollback()

        conn.close()

# Lists all banks in the database.
#
def list_banks():
    conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Bank')
    list = cursor.fetchall()
    if not list:
        print("\nNo banks found.")
    else:
        print('\nbank_id | bank_company | bank_website')
        for l in list:
            print(l[0], '       ', l[1], '         ', l[2])
    conn.close()

# Creates a branch in the branch table. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def open_branch():
    branch_id = input('Give the branch a unique int id: ')
    bank_id = input('Enter the bank id it is associated with: ')
    location = input('Enter the address (max 30 chars): ')
    phone = input('Enter the phone number (no dashes): ')
    if len(location) > 30:
        print('Error: invalid length for address')
    else:    
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            conn.autocommit = False
            cursor = conn.cursor()
            statement = 'INSERT INTO Branch(branch_id, bank_id, branch_location, phone_number) VALUES (%s, %s, %s, %s)'
            cursor.execute(statement,(branch_id, bank_id, location, phone))
            conn.commit()
            print('\nSuccessfully added branch to database.')
        except (Exception, psycopg.DatabaseError) as error:
            print('\nError adding branch to the database: invalid attribute values')
            conn.rollback()

        conn.close()

# Deletes a branch from the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def close_branch():
    branch_id = input('Enter the branch you want to close: ')
    try:
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                    password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        conn.autocommit = False
        cursor = conn.cursor()
        statement = 'DELETE FROM Branch WHERE branch_id = %s'
        cursor.execute(statement, (branch_id,))
        conn.commit()
        print('\nSuccessfully removed branch to database.')
    except (Exception, psycopg.DatabaseError) as error:
        print('\nError closing branch: tellers are still employed.')
        conn.rollback()

    conn.close()

# Lists accounts at a bank.
#
def list_accounts():
    bank_id = input('Enter the id of the bank you want to see: ')
    conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
    cursor = conn.cursor()
    cursor.execute('SELECT account_id, account_customer, account_balance, account_type FROM Account WHERE account_bank = %s ORDER BY account_balance DESC',(bank_id,))
    list = cursor.fetchall()
    if not list:
        print("\nNo accounts found.")
    else:
        print('\nAccount ID | Customer SSN | Balance | Account Type')
        for l in list:
            print(l[0], '         ', l[1], '         ', l[2], '         ',l[3])
    conn.close()

# Lists all branches in the database.
#
def list_branches():
    conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
    cursor = conn.cursor()
    cursor.execute('SELECT branch_id, bank_id, branch_location, phone_number FROM Branch ')
    list = cursor.fetchall()
    if not list:
        print("\nNo branches found")
    else: 
        print('\nBranch ID | Bank ID | Location                  | Phone Number')
        for l in list:
            print(l[0], '       ', l[1], '         ', l[2], '         ', l[3])
    conn.close()
