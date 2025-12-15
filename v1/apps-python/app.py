
from flask import Flask, render_template
from models.db import db
from routes.main import main_bp
from routes.cars import cars_bp
from routes.customers import customers_bp
from routes.reservations import reservations_bp
from routes.sales import sales_bp
from routes.payments import payments_bp



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cars_rental.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

app.register_blueprint(main_bp)
app.register_blueprint(cars_bp)
app.register_blueprint(customers_bp)
app.register_blueprint(reservations_bp)
app.register_blueprint(sales_bp)
app.register_blueprint(payments_bp)

@app.route('/')
def home():
    return render_template('index.html')

if __name__ == '__main__':
    with app.app_context():
        from models.entities import *
        db.create_all()
    app.run(debug=True)
