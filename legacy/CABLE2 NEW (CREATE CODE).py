import mysql.connector as sql
conn=sql.connect(host="localhost",user="root",passwd="manager",database="cable")
if conn.is_connected():
     print("connected successfully")


c1=conn.cursor()
c1.execute('create table customer_profile(code int PRIMARY KEY ,name VARCHAR(30),phone_no int,year int,address VARCHAR(100))')
print("table created")
c1=conn.cursor()
c1.execute('create table maintainance(code int PRIMARY KEY,name VARCHAR(30),fees int,rating int)')
print("table created")
c1.execute('create table suggestion(code int PRIMARY KEY,name VARCHAR(30),suggestion VARCHAR(100))')
print("table created")
print("ROYAL CABLE CONNECTION CENTER")

print("1.ADD DETAILS")
print("2.MAINTAINANCE")
print("3.SUGGESTION")
print("4.EXIT")
choice=int(input("ENTER  UR CHOICE:"))
if choice==1:
     v_code=int(input("ENTER  UR CODE_NO:"))
     v_name=input("ENTER UR NAME:")
     v_phone_no=int(input("ENTER UR PHONE_NO:"))
     v_year=int(input("ENTER THE YEAR U STARTED USING OUR CENTER:"))
     v_address=input("ENTER UR ADDRESS(CITY OR VILLAGE NAME):")
     v_SQL_insert="insert into customer_profile values("+str(v_code)+",'"+v_name+"',"+str(v_phone_no)+","+str(v_year)+",'"+v_address+"')"
     c1.execute(v_SQL_insert)
     print("DETAILS ADDED")
     conn.commit()
if choice==2:
     v_code=int(input("ENTER  UR CODE_NO:"))
     v_name=input("ENTER UR NAME:")
     v_fees=int(input("ENTER CHARGES:"))
     v_rating=float(input("ENTER RATING(out of 10):"))
     v_SQL2_insert="insert into maintainance values("+str(v_code)+",'"+v_name+"',"+str(v_fees)+","+str(v_rating)+")"
     c1.execute(v_SQL2_insert)
     print("DETAILS ADDED")
     conn.commit()

if choice==3:
     v_code=int(input("ENTER CODE_NO:"))
     v_name=input("ENTER UR NAME:")
     v_suggestion=input("ENTER UR SUGGESTION FOR US:")
     v_SQL3_insert="insert into suggestion values("+str(v_code)+",'"+v_name+"','"+v_suggestion+"')"
     c1.execute(v_SQL3_insert)
     print("DETAILS ADDED")
     conn.commit()

if choice==4:
     quit()



     
     
