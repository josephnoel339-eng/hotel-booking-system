from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
from functools import wraps

app = Flask(__name__)
# Database configuration
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'hotel_india_v3.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'super_secret_key'

db = SQLAlchemy(app)

# --- Models ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Hotel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hotel_id = db.Column(db.Integer, db.ForeignKey('hotel.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    hotel = db.relationship('Hotel', backref=db.backref('rooms', lazy=True))

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    guest_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    aadhaar_number = db.Column(db.String(20), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    guests = db.Column(db.Integer, nullable=False)
    room = db.relationship('Room', backref=db.backref('bookings', lazy=True))

# --- Login Required Decorator ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = db.session.get(User, session['user_id'])
        if not user or not user.is_admin:
            flash('Admin access strictly required.')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# --- Database Initialization ---
with app.app_context():
    db.create_all()
    # Seed Admin User
    if not User.query.filter_by(username='admin').first():
        admin_pw = generate_password_hash('admin')
        admin_user = User(username='admin', password=admin_pw, is_admin=True)
        db.session.add(admin_user)
        db.session.commit()
        
    if not Hotel.query.first():
        hotel1 = Hotel(name="Taj Mahal Palace", city="Mumbai", description="Iconic luxury hotel overlooking the Gateway of India.")
        hotel2 = Hotel(name="ITC Gardenia", city="Bangalore", description="A premium eco-friendly hotel in the heart of the garden city.")
        hotel3 = Hotel(name="Leela Palace", city="New Delhi", description="A majestic hotel with stunning architecture and world-class service.")
        hotel4 = Hotel(name="W Goa", city="Goa", description="Vibrant luxury resort with access to the beaches of North Goa.")
        db.session.add_all([hotel1, hotel2, hotel3, hotel4])
        db.session.commit()
        
        rooms = [
            Room(hotel_id=hotel1.id, name="Sea View Suite", type="Suite", price=45000.0, description="Panoramic views of the Arabian Sea."),
            Room(hotel_id=hotel1.id, name="Luxury Grande Room", type="Standard", price=25000.0, description="Elegant room with heritage decor."),
            Room(hotel_id=hotel2.id, name="Club Room", type="Standard", price=18000.0, description="Modern comfort with city views."),
            Room(hotel_id=hotel2.id, name="Peacock Suite", type="Suite", price=60000.0, description="Opulent suite with a private terrace."),
            Room(hotel_id=hotel3.id, name="Grand Deluxe", type="Deluxe", price=22000.0, description="Spacious comfort in the capital."),
            Room(hotel_id=hotel3.id, name="Maharaja Suite", type="Suite", price=85000.0, description="Fit for royalty with plunge pool."),
            Room(hotel_id=hotel4.id, name="Fabulous Room", type="Standard", price=15000.0, description="Chic and vibrant room."),
            Room(hotel_id=hotel4.id, name="Marvelous Suite", type="Suite", price=35000.0, description="Beachfront views and vibrant decor.")
        ]
        db.session.bulk_save_objects(rooms)
        db.session.commit()

    if not Hotel.query.filter_by(name="The Oberoi Amarvilas").first():
        hotel5 = Hotel(name="The Oberoi Amarvilas", city="Agra", description="Stay just 600 meters from the Taj Mahal with uninterrupted views in all rooms.")
        hotel6 = Hotel(name="Rambagh Palace", city="Jaipur", description="Experience the architectural masterpiece that was the former residence of the Maharaja of Jaipur.")
        hotel7 = Hotel(name="Taj Lake Palace", city="Udaipur", description="A floating vision in marble on Lake Pichola, offering unparalleled romance and luxury.")
        hotel8 = Hotel(name="ITC Grand Chola", city="Chennai", description="A palatial tribute to Southern India's greatest empires, combining heritage with modern luxury.")
        
        db.session.add_all([hotel5, hotel6, hotel7, hotel8])
        db.session.commit()
        
        new_rooms = [
            Room(hotel_id=hotel5.id, name="Premier Room", type="Standard", price=35000.0, description="Uninterrupted views of the majestic Taj Mahal."),
            Room(hotel_id=hotel5.id, name="Kohinoor Suite", type="Suite", price=120000.0, description="The epitome of luxury with breathtaking Taj views."),
            Room(hotel_id=hotel6.id, name="Palace Room", type="Standard", price=28000.0, description="Regal elegance and period furniture."),
            Room(hotel_id=hotel6.id, name="Royal Suite", type="Suite", price=95000.0, description="Extravagant suite favored by visiting royalty."),
            Room(hotel_id=hotel7.id, name="Lake View Room", type="Standard", price=32000.0, description="Serene views of Lake Pichola and the City Palace."),
            Room(hotel_id=hotel7.id, name="Grand Presidential Suite", type="Suite", price=150000.0, description="Historically significant suite with timeless grandeur."),
            Room(hotel_id=hotel8.id, name="Executive Club", type="Standard", price=12000.0, description="Impeccable service and sophisticated comfort."),
            Room(hotel_id=hotel8.id, name="Chola Suite", type="Suite", price=45000.0, description="Magnificent suite reflecting the glory of the Chola dynasty.")
        ]
        db.session.bulk_save_objects(new_rooms)
        db.session.commit()

    if not Hotel.query.filter_by(name="The Oberoi Grand").first():
        more_hotels = [
            Hotel(name="The Oberoi Grand", city="Kolkata", description="Fondly known as the 'Grande Dame of Chowringhee' offering ultimate luxury."),
            Hotel(name="Taj Falaknuma Palace", city="Hyderabad", description="A jewel amongst the clouds, experience the opulent lifestyle of the Nizams."),
            Hotel(name="The Ritz-Carlton", city="Pune", description="A beacon of luxury featuring elegant design and remarkable golf course views."),
            Hotel(name="ITC Narmada", city="Ahmedabad", description="A spectacular tribute to Gujarat's architectural heritage."),
            Hotel(name="BrijRama Palace", city="Varanasi", description="A historic palace on the Ganges, reachable only by boat."),
            Hotel(name="Taj Malabar Resort & Spa", city="Kochi", description="Situated on Willingdon Island with magnificent harbor views."),
            Hotel(name="JW Marriott Hotel", city="Chandigarh", description="Luxury 5-star hotel in the heart of India's first planned city."),
            Hotel(name="Taj Swarna", city="Amritsar", description="Contemporary luxury paying homage to Amritsar's rich heritage."),
            Hotel(name="Lalitha Mahal Palace", city="Mysore", description="The second largest palace in Mysore, featuring Renaissance architecture.")
        ]
        db.session.add_all(more_hotels)
        db.session.commit()
        
        more_rooms = [
            Room(hotel_id=more_hotels[0].id, name="Luxury Room", type="Standard", price=16000.0, description="Classic colonial architecture with modern luxury."),
            Room(hotel_id=more_hotels[0].id, name="Classic Suite", type="Suite", price=45000.0, description="Antique furniture and expansive spaces at the Grande Dame."),
            Room(hotel_id=more_hotels[1].id, name="Palace Room", type="Standard", price=42000.0, description="Rich tapestry and wood paneling echoing Nizam's era."),
            Room(hotel_id=more_hotels[1].id, name="Nizam Suite", type="Suite", price=160000.0, description="Unprecedented luxury with private swimming pool access."),
            Room(hotel_id=more_hotels[2].id, name="Deluxe Room", type="Standard", price=15000.0, description="Exquisite room overlooking the lush golf course."),
            Room(hotel_id=more_hotels[2].id, name="Presidential Suite", type="Suite", price=85000.0, description="Sprawling suite with a private dining room and butler."),
            Room(hotel_id=more_hotels[3].id, name="Executive Club", type="Standard", price=11000.0, description="A sophisticated retreat in the bustling commercial capital."),
            Room(hotel_id=more_hotels[3].id, name="Luxury Suite", type="Suite", price=35000.0, description="Spacious suite boasting heritage-inspired decor."),
            Room(hotel_id=more_hotels[4].id, name="Nadidhara Room", type="Standard", price=25000.0, description="Wake up to the serene sounds of the holy Ganges."),
            Room(hotel_id=more_hotels[4].id, name="Maharaja Suite", type="Suite", price=65000.0, description="Regal accommodation with panoramic river views."),
            Room(hotel_id=more_hotels[5].id, name="Tower Room", type="Standard", price=14000.0, description="Views of the Arabian Sea and Willingdon harbor."),
            Room(hotel_id=more_hotels[5].id, name="Sunset Suite", type="Suite", price=48000.0, description="Enjoy vibrant sunsets from your private large balcony."),
            Room(hotel_id=more_hotels[6].id, name="Deluxe Room", type="Standard", price=12000.0, description="Modern luxury room in the heart of Chandigarh."),
            Room(hotel_id=more_hotels[6].id, name="Executive Suite", type="Suite", price=32000.0, description="Premium comforts and magnificent city line views."),
            Room(hotel_id=more_hotels[7].id, name="Luxury Room", type="Standard", price=9500.0, description="A comfortable stay steps away from the Golden Temple."),
            Room(hotel_id=more_hotels[7].id, name="Presidential Suite", type="Suite", price=55000.0, description="The pinnacle of luxury with personalized Taj service."),
            Room(hotel_id=more_hotels[8].id, name="Heritage Room", type="Standard", price=8500.0, description="Experience royal living in a historical palace setting."),
            Room(hotel_id=more_hotels[8].id, name="Viceroy Suite", type="Suite", price=28000.0, description="Grandeur reminiscent of the Mysore Maharajas' lifestyle.")
        ]
        db.session.bulk_save_objects(more_rooms)
        db.session.commit()

# --- Auth Routes ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
        else:
            hashed_pw = generate_password_hash(password)
            new_user = User(username=username, password=hashed_pw)
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please login.')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('login'))

# --- App Routes ---
@app.route('/')
@login_required
def home():
    user = db.session.get(User, session.get('user_id'))
    if not user:
        session.clear()
    hotels = Hotel.query.all()
    return render_template('index.html', username=user.username, is_admin=user.is_admin, hotels=hotels)

@app.route('/my-bookings')
@login_required
def my_bookings():
    user = db.session.get(User, session.get('user_id'))
    if not user:
        session.clear()
        return redirect(url_for('login'))
        
    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.check_in.desc()).all()
    return render_template('my_bookings.html', username=user.username, bookings=bookings)

@app.route('/admin')
@admin_required
def admin_dashboard():
    bookings = Booking.query.order_by(Booking.id.desc()).all()
    return render_template('admin.html', bookings=bookings)

@app.route('/book/<int:room_id>', methods=['GET'])
@login_required
def booking_form(room_id):
    room = db.session.get(Room, room_id)
    if not room:
        return "Room not found", 404
        
    check_in_str = request.args.get('check_in')
    check_out_str = request.args.get('check_out')
    guests = int(request.args.get('guests', 1))
    
    check_in = datetime.strptime(check_in_str, '%Y-%m-%d').date()
    check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
    
    nights = (check_out - check_in).days
    if nights < 1:
        nights = 1
        
    total_price = room.price * guests * nights
    
    return render_template('booking.html', room=room, check_in=check_in_str, check_out=check_out_str, guests=guests, nights=nights, total_price=total_price)

@app.route('/api/check_availability', methods=['POST'])
@login_required
def check_availability():
    data = request.json
    try:
        check_in_str = data['check_in']
        check_out_str = data['check_out']
        check_in = datetime.strptime(check_in_str, '%Y-%m-%d').date()
        check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
        city_filter = data.get('city', '').strip().title()
        hotel_id = data.get('hotel_id', '')
        guests_count = int(data.get('guests', 1))
        
        if check_in >= check_out:
            return jsonify({'success': False, 'message': 'Check-out date must be after check-in date.'}), 400
            
        query = Hotel.query
        if hotel_id:
            query = query.filter(Hotel.id == hotel_id)
        elif city_filter:
            query = query.filter(Hotel.city.ilike(f'%{city_filter}%'))
            
        hotels = query.all()
            
        results = []

        for hotel in hotels:
            hotel_data = {
                'id': hotel.id,
                'name': hotel.name,
                'city': hotel.city,
                'rooms': []
            }
            # Check room availability
            for room in hotel.rooms:
                overlap = Booking.query.filter(
                    Booking.room_id == room.id,
                    Booking.check_in < check_out,
                    Booking.check_out > check_in
                ).first()
                if not overlap:
                    nights = (check_out - check_in).days
                    if nights < 1:
                        nights = 1
                    total_price = room.price * guests_count * nights
                    
                    img_map = {
                        "Suite": "https://images.unsplash.com/photo-1611892440504-42a792e24d32?q=80&w=800&auto=format&fit=crop",
                        "Standard": "https://images.unsplash.com/photo-1590490360182-c33d57733427?q=80&w=800&auto=format&fit=crop",
                        "Deluxe": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?q=80&w=800&auto=format&fit=crop"
                    }
                    hotel_data['rooms'].append({
                        'id': room.id,
                        'name': room.name,
                        'type': room.type,
                        'price': room.price,
                        'total_price': total_price,
                        'description': room.description,
                        'image': img_map.get(room.type, img_map["Standard"])
                    })
            if len(hotel_data['rooms']) > 0:
                results.append(hotel_data)
                
        return jsonify({
            'success': True, 
            'hotels': results
        })
        
    except ValueError as e:
        return jsonify({'success': False, 'message': 'Invalid format.'}), 400

@app.route('/api/book_room', methods=['POST'])
@login_required
def book_room():
    data = request.json
    try:
        room_id = data['room_id']
        check_in = datetime.strptime(data['check_in'], '%Y-%m-%d').date()
        check_out = datetime.strptime(data['check_out'], '%Y-%m-%d').date()
        guests_count = int(data.get('guests', 1))
        guest_name = data.get('guest_name', session.get('username', 'Guest'))
        email = data.get('email', '')
        phone_number = data.get('phone_number', '')
        aadhaar_number = data.get('aadhaar_number', '')
        
        if check_in >= check_out:
            return jsonify({'success': False, 'message': 'Check-out date must be after check-in date.'}), 400
            
        room = db.session.get(Room, room_id)
        if not room:
            return jsonify({'success': False, 'message': 'Room not found.'}), 404
            
        overlap = Booking.query.filter(
            Booking.room_id == room.id,
            Booking.check_in < check_out,
            Booking.check_out > check_in
        ).first()
        
        if overlap:
             return jsonify({'success': False, 'message': 'Room is no longer available.'}), 400
             
        new_booking = Booking(
            user_id=session.get('user_id'),
            room_id=room.id,
            guest_name=guest_name,
            email=email,
            phone_number=phone_number,
            aadhaar_number=aadhaar_number,
            check_in=check_in,
            check_out=check_out,
            guests=guests_count
        )
        db.session.add(new_booking)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'Successfully booked the {room.name} at {room.hotel.name}!',
            'booking_id': new_booking.id
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
