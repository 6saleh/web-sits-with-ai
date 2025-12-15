from flask import Blueprint, request, render_template, redirect, url_for
payments_bp = Blueprint('payments', __name__)
@payments_bp.route('/payments/delete/<int:payment_id>', methods=['POST'])
def delete_payment(payment_id):
    from models.entities import Payment
    from app import db
    payment = Payment.query.get_or_404(payment_id)
    db.session.delete(payment)
    db.session.commit()
    return redirect(url_for('payments.list_payments'))
from flask import Blueprint, request, render_template, redirect, url_for

payments_bp = Blueprint('payments', __name__)


@payments_bp.route('/payments')
def list_payments():
    from models.entities import Payment
    payments = Payment.query.all()
    return render_template('payments.html', payments=payments)

@payments_bp.route('/payments/add', methods=['GET', 'POST'])
def add_payment():
    from models.entities import Payment
    from app import db
    if request.method == 'POST':
        payment = Payment(
            sale_id=request.form['sale_id'],
            amount=request.form['amount'],
            date=request.form['date']
        )
        db.session.add(payment)
        db.session.commit()
        return redirect(url_for('payments.list_payments'))
    return render_template('add_payment.html')
