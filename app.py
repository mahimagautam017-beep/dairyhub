from flask import Flask, render_template,request,redirect
import mysql.connector
app = Flask(__name__)
#Database Connection
conn=mysql.connector.connect(
    host='localhost',
    user='root',
    password="Mahima@123",
    database="dairy_management"
)
cart=[]
# Home page (index.html)
@app.route('/')
def home():
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM product")
    data = cursor.fetchall()

    return render_template('products.html', products=data)

# Optional: dashboard page
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/customer')
def customer():
    return render_template('customer.html')


@app.route('/add_customer', methods=['POST'])
def add_customer():
    name = request.form['name']
    phone = request.form['phone']
    address = request.form['address']

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customer(customer_name, phone, address) VALUES (%s,%s,%s)",
        (name, phone, address)
    )
    conn.commit()

    return "Customer Added Successfully"  

@app.route('/view_customer')
def view_customer():
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customer")
    data = cursor.fetchall()

    return render_template('view_customer.html', customers=data)

@app.route('/delete_customer/<int:id>')
def delete_customer(id):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customer WHERE customer_id=%s", (id,))
    conn.commit()

    return "Customer Deleted Successfully"

@app.route('/edit_customer/<int:id>')
def edit_customer(id):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customer WHERE customer_id=%s", (id,))
    data = cursor.fetchone()

    return render_template('edit_customer.html', customer=data)

@app.route('/update_customer', methods=['POST'])
def update_customer():
    id = request.form['id']
    name = request.form['name']
    phone = request.form['phone']
    address = request.form['address']

    cursor = conn.cursor()
    cursor.execute(
        "UPDATE customer SET customer_name=%s, phone=%s, address=%s WHERE customer_id=%s",
        (name, phone, address, id)
    )
    conn.commit()

    return "Customer Updated Successfully"
  
@app.route('/products')
def products():
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM product")
    data = cursor.fetchall()

    return render_template('products.html', products=data)

@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM product WHERE product_id=%s", (id,))
    product = cursor.fetchone()

    cart.append((product[0],product[1],product[2],1))

    return redirect('/cart')
@app.route('/cart')
def view_cart():
    total = 0
    for item in cart:
        total += item[2]*item[3]

    return render_template('cart.html', cart=cart, total=total)
@app.route('/place_order', methods=['POST'])
def place_order():
    name = request.form['name']
    phone = request.form['phone']
    address = request.form['address']
    cursor = conn.cursor()

    # Insert customer automatically
    cursor.execute("SELECT * FROM customer WHERE phone=%s", (phone,))
    existing = cursor.fetchone()

    if existing:
        # Customer already exists → do nothing
        pass
    else:
        # New customer → insert
        cursor.execute(
            "INSERT INTO customer(customer_name, phone, address) VALUES (%s,%s,%s)",
            (name, phone, address)
        )

    conn.commit()

    # Clear cart after order
    cart.clear()

    return "Order Placed Successfully"
@app.route('/increase/<int:index>')
def increase(index):
    cart[index] = (cart[index][0], cart[index][1], cart[index][2], cart[index][3] + 1)
    return redirect('/cart')

@app.route('/decrease/<int:index>')
def decrease(index):
    if cart[index][3] > 1:
        cart[index] = (cart[index][0], cart[index][1], cart[index][2], cart[index][3] - 1)
    return redirect('/cart')

@app.route('/remove/<int:index>')
def remove(index):
    cart.pop(index)
    return redirect('/cart')
# Run the app
if __name__ == "__main__":
    app.run(host='0.0.0.0',port=5000,debug=True)
