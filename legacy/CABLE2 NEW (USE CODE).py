import mysql.connector as sql
conn=sql.connect(host="localhost",user="root",passwd="manager",database="cable")
if conn.is_connected():
     print("connected successfully")


c1=conn.cursor()
c1.execute('use cable')

print("ROYAL CABLE CONNECTION CENTER")
print("1.ADD DETAILS")
print("2.MAINTAINANCE")
print("3.SUGGESTIONS")
print("4.GET INFO( customer_profile)")
print("5.GET INFO(maintainance)")
print("6.GET INFO(suggestion)")
print("7.EXIT")
choice=int(input("ENTER  UR CHOICE:"))
if choice==1:
     v_code=int(input("ENTER  UR CODE_NO:"))
     v_name=input("ENTER UR NAME:")
     v_phone_no=int(input("ENTER UR PHONE_NO:"))
     v_year=int(input("ENTER THE YEAR U STARTED USING OUR CENTER:"))
     v_address=input("ENTER UR ADDRESS:")
     v_SQL_insert="insert into customer_profile values("+str(v_code)+",'"+v_name+"',"+str(v_phone_no)+","+str(v_year)+",'"+v_address+"')"
     c1.execute(v_SQL_insert)
     print("DETAILS ADDED")
     print("THANK U FOR OUR SUCCESS DEAR CUSTOMERS")
     conn.commit()
if choice==2:
     v_code=int(input("ENTER  UR CODE_NO:"))
     v_name=input("ENTER UR NAME:")
     v_fees=int(input("ENTER CHARGES:"))
     v_rating=float(input("ENTER RATING(out of 10):"))
     v_SQL2_insert="insert into maintainance values("+str(v_code)+",'"+v_name+"',"+str(v_fees)+","+str(v_rating)+")"
     c1.execute(v_SQL2_insert)
     print("DETAILS ADDED")
     print("THANK U FOR OUR SUCCESS DEAR CUSTOMERS")
     
     conn.commit()
if choice==3:
     v_code=int(input("ENTER CODE_NO:"))
     v_name=input("ENTER UR NAME:")
     v_suggestion=input("ENTER UR SUGGESTION FOR US:")
     v_SQL3_insert="insert into suggestion values("+str(v_code)+",'"+v_name+"','"+v_suggestion+"')"
     c1.execute(v_SQL3_insert)
     print("DETAILS ADDED")
     print("THANK U FOR OUR SUCCESS DEAR CUSTOMERS")
     conn.commit()

if choice==4:
     sql_1="select * from customer_profile"
     c1.execute(sql_1)
     a=c1.fetchall()
     for i in a:
          print(i)

if choice==5:
     sql_1="select * from maintainance"
     c1.execute(sql_1)
     a=c1.fetchall()
     for i in a:
          print(i)

if choice==6:
     sql_1="select * from suggestion"
     c1.execute(sql_1)
     a=c1.fetchall()
     for i in a:
          print(i)

if choice==7:
     quit()




     
