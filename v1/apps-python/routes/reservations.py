from flask import Blueprint, request, render_template, redirect, url_for

reservations_bp = Blueprint('reservations', __name__)


@reservations_bp.route('/reservations')
def list_reservations():
    from models.entities import Reservation
    reservations = Reservation.query.all()
    return render_template('reservations.html', reservations=reservations)

@reservations_bp.route('/reservations/add', methods=['GET', 'POST'])
def add_reservation():
    from models.entities import Reservation
    from app import db
    if request.method == 'POST':
        reservation = Reservation(
            car_id=request.form['car_id'],
            customer_id=request.form['customer_id'],
            start_date=request.form['start_date'],
            end_date=request.form['end_date']
        )
        db.session.add(reservation)
        db.session.commit()
        return redirect(url_for('reservations.list_reservations'))
    return render_template('add_reservation.html')

@reservations_bp.route('/reservations/delete/<int:reservation_id>', methods=['POST'])
def delete_reservation(reservation_id):
    from models.entities import Reservation
    from app import db
    reservation = Reservation.query.get_or_404(reservation_id)
    db.session.delete(reservation)
    db.session.commit()
    return redirect(url_for('reservations.list_reservations'))
