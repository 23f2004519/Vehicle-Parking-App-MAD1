from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models.models import db, User, ParkingLot, ParkingSpot, SpotStatus, Reservation
from sqlalchemy import or_

admin_bp = Blueprint('admin_bp', __name__)

@admin_bp.route('/admin')
@login_required
def admin_dashboard():
    return render_template('admin_dashboard.html')

@admin_bp.route('/admin/lots')
def admin_lots():
    lots = ParkingLot.query.all()
    return render_template('admin_lots.html', parking_lots=lots)

@admin_bp.route('/admin/lots/add', methods=['POST'])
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
        maximum_numberof_spots=max_spots)

    db.session.add(new_lot)
    db.session.commit()

    return redirect(url_for('admin_bp.admin_lots'))

@admin_bp.route('/admin/lots/edit/<int:lot_id>', methods=['GET', 'POST'])
def edit_parking_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)

    if request.method == 'POST':
        lot.prime_location_name = request.form['prime_location_name']
        lot.price = request.form['price']
        lot.address = request.form['address']
        lot.pin_code = request.form['pin_code']
        lot.maximum_numberof_spots = request.form['maximum_numberof_spots']
        db.session.commit()
        return redirect(url_for('admin_bp.admin_lots'))

    return render_template('edit_parking_lot.html', lot=lot)

@admin_bp.route('/admin/lots/delete/<int:lot_id>', methods=['POST'])
def delete_parking_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    db.session.delete(lot)
    db.session.commit()
    return redirect(url_for('admin_bp.admin_lots'))

@admin_bp.route('/admin/lots/generate/<int:lot_id>', methods=['GET'])
def generate_spots(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    # Check existing spots count query for this lot
    existing_spots = ParkingSpot.query.filter_by(lot_id=lot.id).count()

    if existing_spots >= lot.maximum_numberof_spots:
        flash("All spots already created.", "info")
        return redirect(url_for('admin_bp.admin_lots'))
    
    spots_to_create = lot.maximum_numberof_spots - existing_spots

    for _ in range(spots_to_create):
        new_spot = ParkingSpot(
            lot_id=lot.id,
            status=SpotStatus.AVAILABLE,
            price=lot.price)
        db.session.add(new_spot)
    db.session.commit()

    return redirect(url_for('admin_bp.admin_lots'))

@admin_bp.route('/admin/spots')
def view_parking_spots():
    spots = ParkingSpot.query.all()
    return render_template('admin_spots.html', spots=spots)

@admin_bp.route('/admin/spots/view/<int:spot_id>')
def view_spot_info(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    return render_template('admin_view_info.html', spot=spot)

@admin_bp.route('/admin/spots/delete/<int:spot_id>', methods=['POST'])
def delete_spot(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    if spot.status == SpotStatus.UNAVAILABLE:
        flash("Cannot delete an occupied spot.", "danger")
        return redirect(url_for('admin_bp.view_parking_spots'))
    db.session.delete(spot)
    db.session.commit()
    return redirect(url_for('admin_bp.view_parking_spots'))

@admin_bp.route('/admin/users')
def view_registered_users():
    users = User.query.filter(User.role != 'admin').all()
    return render_template('admin_users.html', users=users)

@admin_bp.route('/admin/search', methods=['GET'])
@login_required
def admin_search():
    query = request.args.get('query', '').strip()

    lots = []
    if query:
        lots = ParkingLot.query.filter(
            or_(
                ParkingLot.prime_location_name.ilike(f"%{query}%"),
                ParkingLot.address.ilike(f"%{query}%"),
                ParkingLot.pin_code.ilike(f"%{query}%"))).all()
    return render_template('admin_search.html', query=query, lots=lots)

@admin_bp.route('/admin/summary')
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
