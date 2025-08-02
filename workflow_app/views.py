from django.shortcuts import render,redirect
import sqlite3    
import datetime
import smtplib
from email.message import EmailMessage
import re

# step 0 : strip out any numeric characters

def parse_amount(amount_str):
    # Remove everything except digits and decimal point
    cleaned_str = re.sub(r'[^\d.]', '', amount_str)  # <-- Keep digits and dot only
    
    if cleaned_str == '':
        return None  # Empty or invalid input
    
    try:
        value = int(float(cleaned_str))  # Convert to float then int
        return value
    except ValueError:
        return None

# step 1 : establish smtp connection and notify the user

def notify(to_email, subject, body):
    try:
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        sender_email = 'vijayjeeva8@gmail.com'
        sender_password = "xkmo yzus miwd xvkv" 

        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = sender_email 
        msg['To'] = to_email
        msg.set_content(body)

        # SMTP connection
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)

    except Exception as e:
        print(f"Error sending email to {to_email}: {e}")

# Step 2 : Create db for User requests
def link_user_data(name,email,amount):

    # Connect (or create) your SQLite database file
    conn = sqlite3.connect("user_query.db")
    cursor = conn.cursor()

    # Create the approval history table if it doesn't exist
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        amount TEXT,
        status TEXT,          
        timestamp TEXT
    )
    """)

    conn.commit()

    # Step 3 : fill thoses table columns with user data

    time = datetime.datetime.now().isoformat()

    cursor.execute(
        'INSERT INTO user_history (name,email,amount,timestamp) VALUES (?,?,?,?)',
        (name,email,amount,time)
        )
    conn.commit()
    print('User data logged in the database')

    # step 4 : check if the amount is grater than 100 for all rows in db and email the user

    cursor.execute('SELECT id,name,email,amount,status FROM user_history' )
        
    rows = cursor.fetchall()

    for row in rows:
        row_id,name,email,amount,status = row

        if status not in (None, '', 'NULL'):  # Skip already processed rows
            continue
        
        amount_val = parse_amount(amount)
        if amount_val is None:
            # Handle invalid amount input
            print("Invalid amount input")

        else:

            if int(amount_val) >= 100:
                status='Approved'
                cursor.execute(
                'UPDATE user_history SET status=? WHERE id=? AND (status IS NULL OR status = "")',
                (status, row_id)
                )
                conn.commit()

                notify(to_email=email,
                   subject='Approval',
                   body='The amount has been approved')
            
                print('Notification sent')
            
            else:
                status='Not Approved'
                cursor.execute(
                'UPDATE user_history SET status=? WHERE id=?  AND (status IS NULL OR status = "")',(status,row_id)
                )
                conn.commit()

    print("Approval status updated for all records.")

# Create your views here.
def index(request):
    return render(request,'index.html')

def thank_page(request):

    if request.method == 'POST':
        name = request.POST.get("name")
        email = request.POST.get("email")
        amount = request.POST.get("amount")
        link_user_data(name,email,amount)

    return render(request,'thank.html')
    