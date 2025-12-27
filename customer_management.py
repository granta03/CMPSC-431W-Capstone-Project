import psycopg
from dotenv import load_dotenv
import os

# Menu for customer management
#
def customer_menu():
    response = None
    while response != 'quit':
        print('\nSelect customer operation:')
        print('1: add customer')
        print('2: list customers')
        print("type 'quit' to exit this submenu")
        response = input("Enter here: ")

        if response == '1':
            add_customer()
        elif response == '2':
            list_customers()
        elif response != 'quit':
            print('Invalid command.')

# Adds a customer to the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def add_customer():
    customer_ssn = input('Enter the SSN of the customer (no dashes): ')
    customer_fname = input('Enter customer first name (max 50 chars.): ')
    customer_lname = input('Enter customer last name (max 50 chars): ')
    customer_email = input('Enter customer email (max 50 chars.): ')
    customer_phone = input('Enter customer phone number (no dashes): ')
    customer_address = input('Enter customer address (max 70 chars): ')
    customer_state = input('Enter customer state (abbreviation): ')
    customer_zip = input('Enter customer zip code: ')
    
    if (len(customer_fname) > 50 or len(customer_lname) > 50 or 
        len(customer_email) > 50 or len(customer_address) > 70):
        print('Error: invalid length for attributes')
    else:    
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            conn.autocommit = True
            cursor = conn.cursor()
            statement = 'INSERT INTO Customer(customer_ssn, customer_email, customer_phone, ' \
                'customer_address, customer_state, customer_zip, customer_fname, customer_lname) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)'
            cursor.execute(statement,(customer_ssn, customer_email, customer_phone,
                customer_address, customer_state, customer_zip, customer_fname, customer_lname))
            conn.commit()
            print('\nSuccessfully added customer to database.')
        except (Exception, psycopg.DatabaseError) as error:
            print('\nError adding customer to the database.')
            conn.rollback()

        conn.close()

# Lists customers in the database.
#
def list_customers():
    conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
    cursor = conn.cursor()
    cursor.execute('SELECT customer_ssn, customer_fname, customer_lname FROM Customer')
    list = cursor.fetchall()
    print('\nSSN       | First Name        | Last Name')
    for l in list:
        print(l[0], ' ', l[1], '                 ', l[2])
    conn.close()
