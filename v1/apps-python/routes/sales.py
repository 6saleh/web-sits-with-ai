from flask import Blueprint, request, render_template, redirect, url_for

sales_bp = Blueprint('sales', __name__)


@sales_bp.route('/sales')
def list_sales():
    from models.entities import Sale
    sales = Sale.query.all()
    return render_template('sales.html', sales=sales)

@sales_bp.route('/sales/add', methods=['GET', 'POST'])
def add_sale():
    from models.entities import Sale
    from app import db
    if request.method == 'POST':
        sale = Sale(
            car_id=request.form['car_id'],
            customer_id=request.form['customer_id'],
            sale_date=request.form['sale_date'],
            amount=request.form['amount']
        )
        db.session.add(sale)
        db.session.commit()
        return redirect(url_for('sales.list_sales'))
    return render_template('add_sale.html')
