import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

#1️⃣ Connect to MySQL
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="K@rthi&Anj@ni3490",
    database="fraud_detection"
)

if connection.is_connected():
    print("Connected successfully!")

cursor = connection.cursor()

#  Update fraud for existing rows
update_query = """
UPDATE claims
SET fraud = CASE
    WHEN amount_claimed > 50000 OR no_of_previous_claims > 4 THEN 1
    ELSE 0
END
"""
cursor.execute(update_query)
connection.commit()
print("Existing claims updated with correct fraud values.\n")

#  Input new claim and check customer
while True:
    customer_id = int(input("Enter the customer ID: "))

# Check if customer exists
    cursor.execute("SELECT * FROM customers WHERE customer_id = %s", (customer_id,))
    customer = cursor.fetchone()

    if customer:
        print(f"Customer {customer_id} exists: {customer}")
    else:
        print(f"Customer {customer_id} does not exist. Please enter customer age.")
        age = int(input("Enter customer age: "))
    # Insert customer into customers table (only the columns that exist)
        cursor.execute(
        "INSERT INTO customers (customer_id, age) VALUES (%s, %s)",
        (customer_id, age)
        )
        connection.commit()
        print(f"Customer {customer_id} inserted successfully.\n")


#  Input new claim data
        amount_claimed = float(input("Enter the amount claimed: "))
        claim_type = input("Enter the claim type: ")
        no_of_previous_claims = int(input("Enter the no. of previous claims: "))


# Automatic fraud detection

        fraud = 1 if amount_claimed > 50000 or no_of_previous_claims > 4 else 0
        print(" POTENTIALLY FRAUDULENT!" if fraud == 1 else "This claim is GENUINE.")
        choice=input("Do you want to enter another claim?(yes/no): ").lower() 
        if choice!="yes":
            break
insert_query = """
INSERT INTO claims (customer_id, amount_claimed, claim_type, no_of_previous_claims, fraud)
VALUES (%s, %s, %s, %s, %s)
"""
cursor.execute(insert_query, (customer_id, amount_claimed, claim_type, no_of_previous_claims, fraud))
connection.commit()
print("New claim inserted successfully!\n")


#Fetch and show updated tables
df_claims = pd.read_sql("SELECT * FROM claims", connection)
df_customers = pd.read_sql("SELECT * FROM customers", connection)

print("Customers table:")
print(df_customers)
print("\nClaims table with fraud column:")
print(df_claims)

# Close connection

cursor.close()
connection.close()
print("\nDatabase connection closed.")

#to get them in bar charts
#fraud count
fraud_counts=df_claims['fraud'].value_counts()
plt.bar(fraud_counts.index,fraud_counts.values,color=['red','blue'])
plt.xticks([0,1],['genuine','fraud'])
plt.title("Fraud vs genuine claims")
plt.xlabel("claim status")
plt.ylabel("No.of claims")
plt.show()