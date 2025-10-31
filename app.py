from flask import Flask, render_template, request, redirect, url_for, session
from flask_pymongo import PyMongo
from bson.objectid import ObjectId

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# MongoDB connection
app.config["MONGO_URI"] = "mongodb://localhost:27017/banking_app"
mongo = PyMongo(app)

admins = mongo.db.admins
customers = mongo.db.customers

# ---------- HOME ----------
@app.route('/')
def home():
    if 'admin' in session:
        all_customers = customers.find()
        return render_template('admin_dashboard.html', customers=all_customers)
    elif 'customer' in session:
        customer = customers.find_one({'_id': ObjectId(session['customer'])})
        return render_template('customer_dashboard.html', user=customer)
    return redirect(url_for('login'))


# ---------- LOGIN ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role = request.form['role']
        email = request.form['email']
        password = request.form['password']

        if role == 'admin':
            admin = admins.find_one({'email': email, 'password': password})
            if admin:
                session['admin'] = str(admin['_id'])
                return redirect(url_for('home'))
        else:
            customer = customers.find_one({'email': email, 'password': password})
            if customer:
                session['customer'] = str(customer['_id'])
                return redirect(url_for('home'))

        return "Invalid login credentials"
    return render_template('login.html')


# ---------- SIGNUP ----------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        role = request.form['role']
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        if role == 'admin':
            if admins.find_one({'email': email}):
                return "Admin already exists!"
            admins.insert_one({'name': name, 'email': email, 'password': password})
        else:
            if customers.find_one({'email': email}):
                return "Customer already exists!"
            customers.insert_one({'name': name, 'email': email, 'password': password, 'balance': 0.0})
        return redirect(url_for('login'))

    return render_template('signup.html')


# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------- ADMIN ADD CUSTOMER ----------
@app.route('/add_customer', methods=['GET', 'POST'])
def add_customer():
    if 'admin' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        balance = float(request.form['balance'])
        customers.insert_one({'name': name, 'email': email, 'password': password, 'balance': balance})
        return redirect(url_for('home'))

    return render_template('add_customer.html')


# ---------- ADMIN EDIT CUSTOMER ----------
@app.route('/edit_customer/<id>', methods=['GET', 'POST'])
def edit_customer(id):
    if 'admin' not in session:
        return redirect(url_for('login'))

    customer = customers.find_one({'_id': ObjectId(id)})
    if request.method == 'POST':
        new_balance = float(request.form['balance'])
        customers.update_one({'_id': ObjectId(id)}, {'$set': {'balance': new_balance}})
        return redirect(url_for('home'))
    return render_template('edit_customer.html', customer=customer)


# ---------- CUSTOMER DEPOSIT ----------
@app.route('/deposit', methods=['POST'])
def deposit():
    if 'customer' not in session:
        return redirect(url_for('login'))

    amount = float(request.form['amount'])
    customers.update_one({'_id': ObjectId(session['customer'])}, {'$inc': {'balance': amount}})
    return redirect(url_for('home'))


# ---------- CUSTOMER WITHDRAW ----------
@app.route('/withdraw', methods=['POST'])
def withdraw():
    if 'customer' not in session:
        return redirect(url_for('login'))

    amount = float(request.form['amount'])
    user = customers.find_one({'_id': ObjectId(session['customer'])})
    if user['balance'] >= amount:
        customers.update_one({'_id': ObjectId(session['customer'])}, {'$inc': {'balance': -amount}})
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)
