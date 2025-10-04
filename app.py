from flask import Flask, render_template,url_for,request, redirect
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import bcrypt
from bson.objectid import ObjectId
port='5001'
app=Flask(__name__)
load_dotenv()
app.secret_key = os.getenv("SECRET_KEY")
mongo_uri = os.getenv("MONGO_URI")
client = MongoClient(mongo_uri)
db=client["project1"]
collection=db["users"]
#-----------------------#
@ app.route('/')
def index():
    return "running on {port}"

@ app.route('/sign')
def regis():
    return render_template("register.html")
@ app.route('/registration',methods=['post'])
def registration():
    try:
        uname=request.form.get("username")
        password=request.form.get("password")
        phone=request.form.get("phone")
        if not uname or not password or not phone:
            return f"❌ All Fields required uname={uname} password={password} mobile={phone}"
        if collection.find_one({"username":uname}):
            return "❌ User Already Exists"
        # else:
        #     return "✅ Registration Successfull"
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        user_doc={
            "username":uname,
            "password":hashed_password.decode('utf-8'),
            "phone":phone
        }
        collection.insert_one(user_doc)
        return "✅ Registration Successfull"
    except Exception as e:
        return f"{str(e)}"
        
    
    
@ app.route('/login')
def login():
    return render_template("login.html")
@ app.route('/user_login',methods=["POST"])
def user_login():
    username = request.form['username']
    password = request.form['password']
    try:
        user = collection.find_one({"username": username})
        if user:
            stored_hash = user['password'].encode('utf-8')  # stored hash from DB
            input_password = password.encode('utf-8')        # password user typed in
            print("stored password is",stored_hash)
            print("input_password password is",input_password)
            if bcrypt.checkpw(input_password, stored_hash):
                return "✅ Login successful!"
            else:
                return "❌ Invalid password"
        else:
         return "❌ User not found"
    except Exception as e:
        return f"{str(e)}"

# *********************************Admin Page***********************************************************************
@app.route('/admin')
def admin():
    user_list=(collection.find())
    return render_template('admin.html',users=user_list)
@app.route("/delete/<user_id>", methods=["POST"])
def delete_user(user_id):
    print("Deleting:", user_id)  # Debugging
    result=collection.delete_one({"_id": ObjectId(user_id)})
    print("Deleted count:", result.deleted_count)
    return redirect(url_for("admin"))
# EDIT USER
# @app.route('/admin')
# def admin():
#     user_list=(collection.find())
#     return render_template('admin.html',users=user_list)
# @app.route('/admin')
# def admin():
#     user_list=(collection.find())
#     return render_template('admin.html',users=user_list)
@app.route("/admin/edit/<user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    print("enter edit")
    user = collection.find_one({"_id": ObjectId(user_id)})
    if not user:
        return "User not found", 404

    if request.method == "POST":
        username = request.form["username"]
        phone = request.form["phone"]

        collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"username": username, "phone": phone}}
        )
        return redirect(url_for("admin_users"))

    return render_template("edit_user.html", user=user, user_id=user_id)


if __name__ == '__main__':
    app.secret_key = os.getenv("SECRET_KEY")
    app.run(port=port)  # Set custom port here