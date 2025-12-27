import psycopg
from dotenv import load_dotenv
import os

# Menu function to allow for navigation.
#
def employee_menu():
    response = None
    while response != 'quit':
        print('\nSelect employee or teller operation: ')
        print('1. Add employee to a bank')
        print('2. Update role of employee')
        print('3. Terminate/remove employee')
        print('4. List employees at a bank')
        print("type 'quit' to exit this submenu")
        response = input('Enter here: ')
        if response == '1':
            add_employee()
        elif response == '2':
            update_employee()
        elif response == '3':
            terminate_employee()
        elif response == '4':
            list_employees()
        elif response != 'quit':
            print('Invalid command.')
    

# Adds an employee to the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def add_employee():
    ssn = input('Enter SSN of employee (no dashes): ')
    fname = input('Enter first name of employee (max 50 chars.): ')
    lname = input('Enter last name of employee (max 50 chars.): ')
    bank = input('Enter the id of the bank this employee will work at: ')
    role = input('What is the employee\'s role? If teller, type "Teller": ')

    if role == 'Teller':
        branch = input('Enter the branch id of the branch they\'ll work at: ')

    if (len(fname) > 50 or len(lname) > 50 or 
        len(role) > 50):
        print('Error: invalid length for name and/or role.')
    else:    
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            conn.autocommit = False
            cursor = conn.cursor()

            statement = 'INSERT INTO Employee(employee_ssn, employee_role, employee_bank, ' \
                'employee_fname, employee_lname) VALUES (%s, %s, %s, %s, %s)'
            cursor.execute(statement,(ssn, role, bank, fname, lname))

            # detects teller and adds a teller
            if role == 'Teller': 
                cursor.execute('SELECT bank_id FROM Branch WHERE branch_id = %s',(branch,))
                branch_bank = cursor.fetchone()
                cursor.execute('SELECT bank_id FROM Bank WHERE bank_id = %s', (bank,))
                bank_id = cursor.fetchone()

                # the condition checks that both bank and branch exist and the branch is part of the same bank
                if ((branch_bank is not None) and (bank_id is not None) and (branch_bank[0] == bank_id[0])):
                    tellerAdd = 'INSERT INTO Teller(teller_id, teller_branch) VALUES (%s, %s)'
                    cursor.execute(tellerAdd,(ssn, branch,))
                    conn.commit()
                    print('\nSuccessfully added employee to database.')
                else:
                    conn.rollback() 
                    print('\nError adding to the database: the branch/bank does not exist or the branch_bank doesn\'t match the employee bank')
            else:
                conn.commit()
                print('\nSuccessfully added employee to database.')
                
        except (Exception, psycopg.DatabaseError) as error:
            print(error)
            print('\nError adding employee to the database.')
            conn.rollback()
        conn.close()

# Updates an employee's role in the database. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def update_employee():
    ssn = input('Enter SSN of employee of who you want updated (no dashes): ')
    role = input('What is the employee\'s new role?: ')
    if (len(role) > 50):
        print('Error: invalid length for name and/or role.')
    else:    
        try:
            conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
            conn.autocommit = False
            cursor = conn.cursor()
            query = 'SELECT employee_role, employee_bank FROM Employee WHERE employee_ssn = %s'
            cursor.execute(query,(ssn,))
            c = cursor.fetchone()
            oldRole = c[0]
            bank = c[1]
            query = 'UPDATE Employee SET employee_role = %s WHERE employee_ssn = %s'
            cursor.execute(query,(role, ssn))

            if oldRole == 'Teller' and role != 'Teller':
                query = 'DELETE FROM Teller WHERE teller_id = %s'
                cursor.execute(query, (ssn,))
                conn.commit()
                print('\nSuccessfully updated employee and removed teller.')
            elif oldRole != 'Teller' and role == 'Teller':
                branch = input('Enter the branch id of the branch they\'ll work at: ')
                cursor.execute('SELECT bank_id FROM Branch WHERE branch_id = %s',(branch,))
                branch_bank = cursor.fetchone()
                cursor.execute('SELECT bank_id FROM Bank WHERE bank_id = %s', (bank,))
                bank_id = cursor.fetchone()

                # the condition checks that both bank and branch exist and the branch is part of the same bank
                if ((branch_bank is not None) and (bank_id is not None) and (branch_bank[0] == bank_id[0])):
                    tellerAdd = 'INSERT INTO Teller(teller_id, teller_branch) VALUES (%s, %s)'
                    cursor.execute(tellerAdd,(ssn, branch,))
                    conn.commit()
                    print('\nSuccessfully updated employee and added teller.')
                else:
                    conn.rollback() 
                    print('\nError adding to the database: the branch/bank does not exist or the branch_bank doesn\'t match the employee bank')
            elif oldRole == role: # roles are the same so no queries needed
                conn.rollback()
                print('\nRoles are the same. No update.')
            else:
                conn.commit()
                print('\nSuccessfully updated employee to new role.')

        except (Exception, psycopg.DatabaseError) as error:
            print('\nError updating employee in the database.')
            conn.rollback()
        conn.close()

# deletes an employee and teller if applicable. Basic transaction syntax provided by:
# https://www.geeksforgeeks.org/python/python-postgresql-transaction-management-using-commit-and-rollback/
#
def terminate_employee():
    ssn = input('Enter SSN of employee of who you want terminated: ')  
    try:
        conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                   password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
        conn.autocommit = False
        cursor = conn.cursor()
        cursor.execute('SELECT employee_role FROM Employee WHERE employee_ssn = %s',(ssn,))
        role = cursor.fetchone()
        if role[0] == 'Teller': # remove teller too
            cursor.execute('DELETE FROM Teller WHERE teller_id = %s',(ssn,))
            cursor.execute('DELETE FROM Employee WHERE employee_ssn = %s',(ssn,))
            conn.commit()
            print('Successfully terminated/removed employee and associated teller.')
        else:
            cursor.execute('DELETE FROM Employee WHERE employee_ssn = %s',(ssn,))
            conn.commit()
            print('\nSuccessfully terminated/removed employee.')
    except (Exception, psycopg.DatabaseError) as error:
        print('\nError removing employee in the database.')
        conn.rollback()
    conn.close()

# Lists all employees in the database at a certain bank.
#
def list_employees():
    bank = input("Type the ID of the bank you want to see employees for: ")
    conn = psycopg.connect(dbname=os.getenv("PG_DBNAME"), user=os.getenv("PG_USER"), 
                       password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST"), port=os.getenv("PG_PORT"))
    cursor = conn.cursor()
    cursor.execute('SELECT employee_ssn, employee_fname, employee_lname, employee_role FROM Employee WHERE employee_bank = %s',(bank,))
    list = cursor.fetchall()
    if not list:
        print("No employees or tellers found.")
    else:
        print('\nSSN    | First Name | Last Name | Role')
        for l in list:
            print(l[0], '       ', l[1], '         ', l[2], '         ', l[3])
    conn.close()
