from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import pickle
import json
import numpy as np

app = Flask(__name__)

app.secret_key = "your_secret_key"  # Required for session handling

# Fake user database (Replace this later with an actual database)
users = {}


@app.route("/signup", methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']

        if username in users:
            return "User already exists! Try a different username."
        users[username] = password
        return redirect(url_for('login'))  # Redirect to login page after signup
    
    return render_template("signup.html")

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:
            session['user'] = username  # Store user in session
            return redirect(url_for('index'))  # Redirect to home page
        else:
            return "Invalid credentials! Try again."

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop('user', None)  # Remove user session
    return redirect(url_for('login'))  # Redirect to login page



# Load Model & Data
model = pickle.load(open('banglore_home_prices_model.pickle', 'rb'))
with open('columns.json', 'r') as f:
    data_columns = json.load(f)
locations = data_columns['data_columns'][3:]  # Extract locations

@app.route("/", methods=['GET', 'POST'])
def index():
    if 'user' not in session:  # Check if user is logged in
        return redirect(url_for('login'))  # Redirect to login page

    price = None  # Default: No price shown
    if request.method == 'POST':
        try:
            location = request.form['location']
            sqft = float(request.form['sqft'])
            bhk = int(request.form['bhk'])
            bath = int(request.form['bath'])

            # Prepare input for model
            x = np.zeros(len(data_columns['data_columns']))
            x[0] = sqft
            x[1] = bath
            x[2] = bhk
            if location in locations:
                loc_index = data_columns['data_columns'].index(location)
                x[loc_index] = 1

            # Predict price
            price = round(model.predict([x])[0], 2)

        except Exception as e:
            print("Error:", e)

    return render_template("index.html", locations=locations, price=price)


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json  # Get JSON data from JS
        location = data.get('location', '')
        sqft = float(data.get('sqft', 0))
        bhk = int(data.get('bhk', 0))
        bath = int(data.get('bath', 0))

        # Prepare input for model
        x = np.zeros(len(data_columns['data_columns']))
        x[0] = sqft
        x[1] = bath
        x[2] = bhk
        if location in locations:
            loc_index = data_columns['data_columns'].index(location)
            x[loc_index] = 1

        # Predict price
        price = round(model.predict([x])[0], 2)

        return jsonify({"price": price})

    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)
