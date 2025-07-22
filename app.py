from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv 
from datetime import datetime
from sqlalchemy import or_
import os

from models import db, User, init_db, ParkingLot, ParkingSpot, SpotStatus, Reservation

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'instance', 'parking_app.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

init_db(app)  

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) if user_id else None

@app.route('/')
def home():
    return render_template("login.html")

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        address = request.form.get('address')
        state = request.form.get('state')
        city = request.form.get('city')

        if password != confirm_password:
            return render_template('signup.html', error="Passwords do not match")

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('signup.html', error="Email already registered. Please login.")

        username = first_name + " " + last_name

        new_user = User(
            username=username,
            email=email,
            password=password,
            address=address,
            state=state,
            city=city,
            role='user'
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('home'))

    return render_template("signup.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and user.password == password:
            login_user(user)
            # Role-based redirection
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
            
        else:
            return render_template('login.html', error="Invalid credentials")
    
    return render_template('login.html')

@app.route('/user_dashboard')
@login_required
def user_dashboard():
    query = request.args.get('query', '')

    # Fetch user's reservation history
    history = (
        db.session.query(Reservation)
        .join(ParkingSpot)
        .join(ParkingLot)
        .filter(Reservation.user_id == current_user.id)
        .order_by(Reservation.parking_timestamp.desc())
        .all()
    )

    # Fetch available lots matching query (or all)
    if query:
        lots = (
            db.session.query(ParkingLot)
            .filter(
                or_(
                    ParkingLot.prime_location_name.ilike(f"%{query}%"),
                    ParkingLot.address.ilike(f"%{query}%"),
                    ParkingLot.pin_code.ilike(f"%{query}%")
                )
            )
            .all()
        )
    else:
        lots = ParkingLot.query.all()

    # Count available spots for each lot
    for lot in lots:
        lot.available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status=SpotStatus.AVAILABLE).count()

    return render_template(
        'user_dashboard.html',
        user=current_user,
        history=history,
        lots=lots,
        query=query
    )

@app.route('/user_summary')
@login_required
def user_summary():
    history = Reservation.query.filter_by(user_id=current_user.id).order_by(Reservation.parking_timestamp.desc()).all()
    return render_template('user_summary.html', user=current_user, history=history)

@app.route('/admin/summary')
def admin_summary():
    reservations = Reservation.query.order_by(Reservation.parking_timestamp.desc()).all()

    for r in reservations:
        r.user_name = r.user.username
        r.lot_id = r.spot.lot_id
        if r.leaving_timestamp:
            r.duration = r.leaving_timestamp - r.parking_timestamp
        else:
            r.duration = None

    return render_template("admin_summary.html", reservations=reservations)

@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.address = request.form['address']
        current_user.city = request.form['city']
        current_user.state = request.form['state']
        db.session.commit()
        print("Profile updated successfully")
        return redirect(url_for('user_dashboard'))
    
    return render_template('edit_profile.html', user=current_user)

@app.route('/search_parking')
@login_required
def search_parking():
    return redirect(url_for('user_dashboard', query=request.args.get('query')))

@app.route('/book_spot/<int:lot_id>/<int:spot_id>', methods=['GET', 'POST'])
@login_required
def book_spot(lot_id, spot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    spot = ParkingSpot.query.get_or_404(spot_id)

    if request.method == 'POST':
        vehicle_number = request.form.get("vehicle_number")
        if not vehicle_number:
            flash("Please enter your vehicle number.", "warning")
            return redirect(request.url)
        
        new_reservation = Reservation(
            spot_id=spot.id,
            user_id=current_user.id,
            parking_cost=lot.price,
            vehicle_number=vehicle_number
        )
        spot.status = SpotStatus.UNAVAILABLE
        db.session.add(new_reservation)
        db.session.commit()
        flash("Spot Reserved!", "success")
        return redirect(url_for('user_dashboard'))

    return render_template("book_form.html", lot=lot, spot=spot, user=current_user)


@app.route('/reserve_spot_form/<int:lot_id>')
@login_required
def reserve_spot_form(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    # Find first available spot
    spot = ParkingSpot.query.filter_by(lot_id=lot.id, status=SpotStatus.AVAILABLE).first()
    if not spot:
        flash("No available spot in this lot!", "warning")
        return redirect(url_for('user_dashboard'))

    # Create reservation
    new_reservation = Reservation(
        spot_id=spot.id,
        user_id=current_user.id,
        parking_cost=lot.price,
        vehicle_number="XX-00-XX00"  # Dummy vehicle number
    )
    spot.status = SpotStatus.UNAVAILABLE
    db.session.add(new_reservation)
    db.session.commit()

    flash("Spot reserved!", "success")
    return redirect(url_for('user_dashboard'))

@app.route('/release/<int:spot_id>')
@login_required
def release_spot_form(spot_id):
    reservation = Reservation.query.filter_by(spot_id=spot_id, user_id=current_user.id).order_by(Reservation.parking_timestamp.desc()).first()
    if reservation and not reservation.leaving_timestamp:
        reservation.leaving_timestamp = datetime.utcnow()
        # Calculate parking cost
        duration_seconds = (reservation.leaving_timestamp - reservation.parking_timestamp).total_seconds()
        duration_hours = duration_seconds / 3600

        spot = ParkingSpot.query.get(spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        price_per_hour = float(lot.price)
        

        total_cost = round(duration_hours * price_per_hour, 2)
        reservation.parking_cost = total_cost

        print(f"User {current_user.username} released spot {spot_id}, Cost: ₹{total_cost}")

        spot.status = SpotStatus.AVAILABLE
        db.session.commit()
        flash("Spot Released!", "success")
    return redirect(url_for('user_dashboard'))


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/admin_dashboard')
def admin_dashboard():
    return render_template('admin_dashboard.html')


@app.route('/admin/lots')
def admin_lots():
    lots = ParkingLot.query.all()
    return render_template('admin_lots.html', parking_lots=lots)

@app.route('/admin/lots/add', methods=['POST'])
def add_parking_lot():
    prime_location_name = request.form.get('prime_location_name')
    price = request.form.get('price')
    address = request.form.get('address')
    pin_code = request.form.get('pin_code')
    max_spots = request.form.get('maximum_numberof_spots')

    new_lot = ParkingLot(
        prime_location_name=prime_location_name,
        price=price,
        address=address,
        pin_code=pin_code,
        maximum_numberof_spots=max_spots
    )

    db.session.add(new_lot)
    db.session.commit()

    return redirect(url_for('admin_lots'))

@app.route('/admin/lots/edit/<int:lot_id>', methods=['GET', 'POST'])
def edit_parking_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)

    if request.method == 'POST':
        lot.prime_location_name = request.form['prime_location_name']
        lot.price = request.form['price']
        lot.address = request.form['address']
        lot.pin_code = request.form['pin_code']
        lot.maximum_numberof_spots = request.form['maximum_numberof_spots']
        db.session.commit()
        return redirect(url_for('admin_lots'))

    return render_template('edit_parking_lot.html', lot=lot)

@app.route('/admin/lots/delete/<int:lot_id>', methods=['POST'])
def delete_parking_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    db.session.delete(lot)
    db.session.commit()
    return redirect(url_for('admin_lots'))

@app.route('/admin/lots/generate/<int:lot_id>', methods=['GET'])
def generate_spots(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    # Check existing spots
    existing_spots = ParkingSpot.query.filter_by(lot_id=lot.id).count()

    if existing_spots >= lot.maximum_numberof_spots:
        flash("All spots already created.", "info")
        return redirect(url_for('admin_lots'))
    
    spots_to_create = lot.maximum_numberof_spots - existing_spots

    for _ in range(spots_to_create):
        new_spot = ParkingSpot(
            lot_id=lot.id,
            status=SpotStatus.AVAILABLE,
            price=lot.price
        )
        db.session.add(new_spot)
    db.session.commit()

    return redirect(url_for('admin_lots'))

@app.route('/admin/spots')
def view_parking_spots():
    spots = ParkingSpot.query.all()
    return render_template('admin_spots.html', spots=spots)

@app.route('/admin/spots/view/<int:spot_id>')
def view_spot_info(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    return render_template('admin_view_info.html', spot=spot)

@app.route('/admin/spots/delete/<int:spot_id>', methods=['POST'])
def delete_spot(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    if spot.status == SpotStatus.UNAVAILABLE:
        flash("Cannot delete an occupied spot.", "danger")
        return redirect(url_for('view_parking_spots'))
    db.session.delete(spot)
    db.session.commit()
    return redirect(url_for('view_parking_spots'))

@app.route('/admin/users')
def view_registered_users():
    users = User.query.filter(User.role != 'admin').all()
    return render_template('admin_users.html', users=users)

@app.route('/admin/search', methods=['GET'])
@login_required
def admin_search():
    query = request.args.get('query', '').strip()

    lots = []
    if query:
        lots = ParkingLot.query.filter(
            or_(
                ParkingLot.prime_location_name.ilike(f"%{query}%"),
                ParkingLot.address.ilike(f"%{query}%"),
                ParkingLot.pin_code.ilike(f"%{query}%")
            )
        ).all()
    return render_template('admin_search.html', query=query, lots=lots)


if __name__ == '__main__':
    app.run(debug=True)
