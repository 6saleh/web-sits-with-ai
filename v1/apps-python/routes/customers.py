from flask import Blueprint, request, render_template, redirect, url_for

customers_bp = Blueprint('customers', __name__)


@customers_bp.route('/customers')
def list_customers():
    from models.entities import Customer
    customers = Customer.query.all()
    return render_template('customers.html', customers=customers)

@customers_bp.route('/customers/add', methods=['GET', 'POST'])
def add_customer():
    from models.entities import Customer
    from app import db
    if request.method == 'POST':
        customer = Customer(
            name=request.form['name'],
            phone=request.form['phone'],
            email=request.form['email']
        )
        db.session.add(customer)
        db.session.commit()
        return redirect(url_for('customers.list_customers'))
    return render_template('add_customer.html')

@customers_bp.route('/customers/edit/<int:customer_id>', methods=['GET', 'POST'])
def edit_customer(customer_id):
    from models.entities import Customer
    from app import db
    customer = Customer.query.get_or_404(customer_id)
    if request.method == 'POST':
        customer.name = request.form['name']
        customer.phone = request.form['phone']
        customer.email = request.form['email']
        db.session.commit()
        return redirect(url_for('customers.list_customers'))
    return render_template('edit_customer.html', customer=customer)

@customers_bp.route('/customers/delete/<int:customer_id>', methods=['POST'])
def delete_customer(customer_id):
    from models.entities import Customer
    from app import db
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    return redirect(url_for('customers.list_customers'))
