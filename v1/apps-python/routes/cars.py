from flask import Blueprint, request, render_template, redirect, url_for

cars_bp = Blueprint('cars', __name__)


@cars_bp.route('/cars')
def list_cars():
    from models.entities import Car
    cars = Car.query.all()
    return render_template('cars.html', cars=cars)

@cars_bp.route('/cars/add', methods=['GET', 'POST'])
def add_car():
    from models.entities import Car
    from app import db
    if request.method == 'POST':
        car = Car(
            brand=request.form['brand'],
            model=request.form['model'],
            year=request.form['year'],
            price=request.form['price'],
            status=request.form['status']
        )
        db.session.add(car)
        db.session.commit()
        return redirect(url_for('cars.list_cars'))
    return render_template('add_car.html')

@cars_bp.route('/cars/edit/<int:car_id>', methods=['GET', 'POST'])
def edit_car(car_id):
    from models.entities import Car
    from app import db
    car = Car.query.get_or_404(car_id)
    if request.method == 'POST':
        car.brand = request.form['brand']
        car.model = request.form['model']
        car.year = request.form['year']
        car.price = request.form['price']
        car.status = request.form['status']
        db.session.commit()
        return redirect(url_for('cars.list_cars'))
    return render_template('edit_car.html', car=car)

@cars_bp.route('/cars/delete/<int:car_id>', methods=['POST'])
def delete_car(car_id):
    from models.entities import Car
    from app import db
    car = Car.query.get_or_404(car_id)
    db.session.delete(car)
    db.session.commit()
    return redirect(url_for('cars.list_cars'))
