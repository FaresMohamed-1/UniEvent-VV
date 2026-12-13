from flask import Flask, render_template, request, redirect, url_for, session, flash, g, jsonify, send_file
from werkzeug.utils import secure_filename
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from database import init_db, seed_db, get_db_connection, get_event_details, get_event_sponsors, get_event_materials, validate_promo_code, create_booking_with_details, verify_ticket_code, check_in_ticket, get_all_merch, create_merch_order, get_user_orders, get_order_details, get_user_notifications, mark_notification_read, create_notification, get_event_comments, add_event_comment, get_event_tasks, assign_volunteer_task, get_certificates_by_user, get_all_categories, create_new_event, get_all_users, get_pending_events, approve_event, get_admin_reports, get_tickets_by_booking, get_merch_details, search_events, filter_events_by_category, get_upcoming_events, check_login, register_user, get_user_profile, get_organizer_events, get_user_bookings, get_event_speakers, get_seat_availability, check_seat_availability, get_user_volunteer_tasks, get_available_volunteer_tasks, get_user_loyalty_level, claim_loyalty_gift, get_recommended_events, get_event_attendees, get_event_by_id_and_organizer, get_all_venues, register_sponsor, get_events_for_sponsor, add_event_sponsorship, get_all_transport, create_transport_record, get_event_transport, get_transport_by_id, update_transport_record, delete_transport_record, get_organizer_analytics, check_event_conflict, get_organizer_ops_reports, get_admin_financials, get_operations_analytics, get_qa_metrics, get_attended_events, get_volunteer_task_details, get_certificate_by_id, get_event_volunteers, add_volunteer_task_by_email, create_speaker_application, get_event_speaker_applications, update_speaker_application_status, set_reset_token, verify_reset_token, update_password, update_user_profile, get_user_speaker_applications, get_speaker_opportunity_events, create_organizer_profile, get_organizer_profile, update_organizer_profile, get_speaker_analytics, get_top_performing_events, get_invoice_details, get_event_team_members, search_users_for_assignment, create_refund_request, get_pending_refunds, process_refund, apply_promo_to_total, generate_event_seats, get_event_seat_layout, delete_event, get_all_events_admin, get_certificate_details
import os
from fpdf import FPDF
import re
import qrcode
from io import BytesIO
from functools import wraps

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# --- Decorators ---

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            # Store next URL to redirect back after login
            return redirect(url_for('login', next=request.path))
        return f(*args, **kwargs)
    return decorated_function

def organizer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.path))
        if session.get('role_id') != 2:
            flash('Access denied. Organizer privileges required.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.path))
        if session.get('role_id') != 3:
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# --- Core Routes ---
@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    query = request.args.get('q')
    category = request.args.get('c')
    categories = get_all_categories()
    
    if query:
        result = search_events(query, page=page)
    elif category:
        result = filter_events_by_category(category, page=page)
    else:
        result = get_upcoming_events(page=page)
    
    featured_events = get_top_performing_events(limit=3)
    return render_template('public/index.html', 
                         events=result['rows'], 
                         pagination=result,
                         current_category=category, 
                         current_query=query, 
                         categories=categories, 
                         featured_events=featured_events)

@app.route('/certificate/view/<int:cert_id>')
def view_certificate_by_id(cert_id):
    cert = get_certificate_by_id(cert_id)
    
    if not cert:
        return "Certificate not found", 404

    # Check for volunteer info
    volunteer_task = get_volunteer_task_details(cert['User_ID'], cert['Event_ID'])
    task_name = volunteer_task['Task_Name'] if volunteer_task else None
        
    return render_template('public/certificate_view.html', 
                          user_name=f"{cert['First_Name']} {cert['Last_Name']}",
                          event_name=cert['Event_Name'],
                          event_date=cert['Event_Date'],
                          cert_id=cert_id,  # Pass Cert ID
                          title=cert['Title'],
                          task_name=task_name,
                          theme_color=cert['Certificate_Color'],
                          theme_style=cert['Certificate_Style'])

@app.route('/certificate/<int:booking_id>') # Legacy/Booking Support
def view_certificate(booking_id):
    # This route is kept for backward compatibility if any old links exist, 
    # but we should prefer using Cert_ID now.
    # We'll try to find the cert associated with this booking's user/event.
    conn = get_db_connection()
    booking = conn.execute("SELECT User_ID, Event_ID FROM BOOKING WHERE Booking_ID=?", (booking_id,)).fetchone()
    if booking:
        cert = conn.execute("SELECT Cert_ID FROM CERTIFICATE WHERE User_ID=? AND Event_ID=?", (booking['User_ID'], booking['Event_ID'])).fetchone()
        conn.close()
        if cert:
            return redirect(url_for('view_certificate_by_id', cert_id=cert['Cert_ID']))
    
    conn.close()
    return "Certificate record not found. Please contact support.", 404

@app.route('/about')
def about():
    return render_template('public/about.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = check_login(email)
        if user and check_password_hash(user['Password'], password):
            session['user_id'] = user['User_ID']
            session['role_id'] = user['Role_ID']
            session['user_name'] = f"{user['First_Name']} {user['Last_Name']}"
            flash('Logged in successfully!', 'success')
            next_url = request.args.get('next')
            return redirect(next_url) if next_url else redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'login_error')
    return render_template('public/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        password = request.form['password']
        role = request.form.get('role', '1')

        # Only students and organizers can sign themselves up
        if role not in ('1', '2'):
            flash('Please choose Student or Organizer.', 'error')
            return render_template('public/register.html')
        
        # Password Validation
        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'error')
        elif not re.search(r"[A-Z]", password):
            flash('Password must contain at least one uppercase letter.', 'error')
        elif not re.search(r"[a-z]", password):
            flash('Password must contain at least one lowercase letter.', 'error')
        elif not re.search(r"\d", password):
            flash('Password must contain at least one digit.', 'error')
        elif not re.search(r"[\W_]", password): # \W matches anything not a letter/digit/underscore. Underscore included for safety.
            flash('Password must contain at least one special character.', 'error')
        
        elif register_user(request.form['first_name'], request.form['last_name'], request.form['email'], generate_password_hash(password), int(role)):
            flash('Registration successful!', 'success')
            return redirect(url_for('login'))
        flash('Email already registered.', 'error')
    return render_template('public/register.html')

def send_reset_link(email, link):
    """Stands in for email: the link goes to the server console, never to the page."""
    app.logger.warning("SIMULATED EMAIL to %s: reset your password at %s", email, link)

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        import uuid
        token = str(uuid.uuid4())
        
        conn = get_db_connection()
        user = conn.execute("SELECT User_ID FROM USER WHERE Email=?", (email,)).fetchone()
        conn.close()
        
        if user:
            set_reset_token(email, token)
            reset_link = url_for('reset_password', token=token, _external=True)
            send_reset_link(email, reset_link)
        # The same answer either way, so the page does not reveal who is registered.
        flash('If that email exists, a reset link has been sent.', 'success')
            
        return redirect(url_for('login'))
        
    return render_template('public/forgot_password.html')

@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    user = verify_reset_token(token)
    if not user:
        flash('Invalid or expired reset token.', 'error')
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        password = request.form['password']
        
        if len(password) < 8:
             flash('Password must be at least 8 characters.', 'error')
             return render_template('public/reset_password.html', token=token)
             
        update_password(user['User_ID'], generate_password_hash(password))
        flash('Your password has been reset. Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('public/reset_password.html', token=token)



@app.route('/dashboard')
@login_required
def dashboard():
        
    user_id = session['user_id']
    profile = get_user_profile(user_id) # Keep profile for all dashboards
    
    if session['role_id'] == 2: # Organizer
        events_result = get_organizer_events(user_id, page=1, per_page=10)
        events = events_result['rows'] if isinstance(events_result, dict) else events_result
        org_profile = get_organizer_profile(user_id)
        return render_template('organizer/dashboard_organizer.html', profile=profile, events=events, org_profile=org_profile)
    elif session['role_id'] == 1: # Student
        bookings_result = get_user_bookings(user_id, page=1, per_page=10)
        bookings = bookings_result['rows'] if isinstance(bookings_result, dict) else bookings_result
        certificates = get_certificates_by_user(user_id)
        orders = get_user_orders(user_id) 
        volunteer_tasks = get_user_volunteer_tasks(user_id)
        attended_result = get_attended_events(user_id, page=1, per_page=5)
        attended_events = attended_result['rows'] if isinstance(attended_result, dict) else attended_result
        speaker_apps = get_user_speaker_applications(user_id)
        loyalty_stats = get_user_loyalty_level(user_id)
        
        # Recommendations
        recommendations = get_recommended_events(user_id)
        if not recommendations:
            all_upcoming_result = get_upcoming_events(page=1, per_page=3)
            all_upcoming = all_upcoming_result['rows'] if isinstance(all_upcoming_result, dict) else all_upcoming_result
            recommendations = all_upcoming[:3]

        return render_template('student/dashboard_student.html', 
                             profile=profile, 
                             bookings=bookings, 
                             certificates=certificates, 
                             orders=orders, 
                             volunteer_tasks=volunteer_tasks, 
                             speaker_apps=speaker_apps,
                             recommendations=recommendations,
                             attended_events=attended_events,
                             loyalty_stats=loyalty_stats)
    elif session['role_id'] == 3: # Admin
        stats = get_admin_reports()
        return render_template('admin/dashboard_admin.html', profile=profile, stats=stats)
    
    return redirect(url_for('index')) # Fallback, though all roles should be covered

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone_number')
        bio = request.form.get('bio')
        
        profile_picture = None
        if 'profile_picture' in request.files:
            file = request.files['profile_picture']
            if file and file.filename:
                # Basic validation or random name
                filename = secure_filename(f"pfp_{user_id}_{file.filename}")
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'profiles', filename)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                file.save(file_path)
                profile_picture = f"uploads/profiles/{filename}"

        if update_user_profile(user_id, first_name, last_name, email, phone, bio, profile_picture):
             flash('Profile updated successfully!', 'success')
        else:
             flash('Failed to update profile.', 'error')
        
        return redirect(url_for('profile'))

    user = get_user_profile(user_id)
    return render_template('shared/profile.html', user=user)

@app.route('/profile/change-password', methods=['POST'])
def change_password():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    current_pw = request.form['current_password']
    new_pw = request.form['new_password']
    confirm_pw = request.form['confirm_password']
    
    conn = get_db_connection()
    user = conn.execute("SELECT Password FROM USER WHERE User_ID=?", (session['user_id'],)).fetchone()
    conn.close()
    
    if not user or not check_password_hash(user['Password'], current_pw):
        flash('Incorrect current password.', 'error')
        return redirect(url_for('profile'))
        
    if new_pw != confirm_pw:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('profile'))
        
    hashed_pw = generate_password_hash(new_pw)
    if update_password(session['user_id'], hashed_pw):
        flash('Password updated successfully.', 'success')
    else:
        flash('Failed to update password.', 'error')
        
    return redirect(url_for('profile'))

@app.route('/loyalty/claim_gift', methods=['POST'])
def claim_gift():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    success, msg = claim_loyalty_gift(session['user_id'])
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'error')
        
    return redirect(url_for('dashboard'))

@app.route('/organizer/branding', methods=['GET', 'POST'])
def organizer_branding():
    if 'user_id' not in session or session['role_id'] != 2: return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    if request.method == 'POST':
        company_name = request.form['company_name']
        category = request.form['category']
        description = request.form['description']
        website_link = request.form['website_link']
        
        logo_path = None
        if 'logo' in request.files:
            file = request.files['logo']
            if file and file.filename:
                filename = secure_filename(f"logo_{user_id}_{file.filename}")
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'logos', filename)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                file.save(file_path)
                logo_path = f"uploads/logos/{filename}"
        
        # Check if exists to decide update vs create
        existing = get_organizer_profile(user_id)
        if existing:
            if update_organizer_profile(user_id, company_name, category, description, website_link, logo_path):
                flash('Branding updated successfully!', 'success')
            else:
                flash('Error updating branding.', 'error')
        else:
            if create_organizer_profile(user_id, company_name, category, description, website_link, logo_path):
                flash('Branding profile created!', 'success')
            else:
                flash('Error creating branding profile.', 'error')
                
        return redirect(url_for('organizer_branding'))
        
    profile = get_organizer_profile(user_id)
    return render_template('organizer/branding.html', profile=profile)

@app.route('/event/<int:event_id>')
def event_details(event_id):
    event = get_event_details(event_id)
    if not event: return redirect(url_for('index'))
    context = {
        'event': event,
        'speakers': get_event_speakers(event_id),
        'seats': get_seat_availability(event_id),
        'sponsors': get_event_sponsors(event_id),
        'materials': get_event_materials(event_id),
        'transport': get_event_transport(event_id)
    }
    return render_template('public/event_details.html', **context)

    return render_template('public/event_details.html', **context)

@app.route('/event/<int:event_id>/seats')
def event_seats_api(event_id):
    seats, venue = get_event_seat_layout(event_id)
    if not seats: return jsonify({'error': 'No seats found'}), 404
    
    # Convert Row objects to dict
    seats_list = [dict(s) for s in seats]
    
    venue_data = {}
    if venue:
         venue_data = {'rows': venue['Total_Rows'], 'cols': venue['Total_Columns']}
         
    return jsonify({'seats': seats_list, 'venue': venue_data})

@app.route('/event/<int:event_id>/select_seats')
def select_seats_page(event_id):
    # This page will use JS to fetch /seats and render the grid
    event = get_event_details(event_id)
    if not event: return redirect(url_for('index'))
    return render_template('public/seat_selection.html', event=event)

# --- Booking & Advanced Routes ---

@app.route('/cart/add_event/<int:event_id>', methods=['POST'])
def add_to_cart(event_id):
    if 'cart' not in session:
        session['cart'] = []
    
    # Parse quantity inputs (format: quantity_1, quantity_2, etc for Type_ID)
    seat_types = {}
    seat_ids = request.form.getlist('seat_ids[]')
    
    if seat_ids:
        # User selected specific seats
        pass # Logic handled in cart item construction
    else:
        # Traditional Quantity selection
        for key, value in request.form.items():
            if key.startswith('quantity_'):
                type_id = int(key.replace('quantity_', ''))  # Convert to int
                quantity = int(value) if value else 0
                if quantity > 0:
                    seat_types[type_id] = quantity
    
    promo_code = request.form.get('promo_code')
    
    if not seat_types and not seat_ids:
        flash('Please select at least one ticket or seat.', 'error')
        return redirect(url_for('event_details', event_id=event_id))
    
    transport_id = request.form.get('transport_id')

    item = {
        'type': 'event',
        'event_id': event_id,
        'seat_types': seat_types,  # {type_id: quantity}
        'seat_ids': [int(sid) for sid in seat_ids],
        'promo_code': promo_code,
        'transport_id': transport_id
    }
    
    cart = session['cart']
    cart.append(item)
    session['cart'] = cart
    
    flash('Tickets added to cart!', 'success')
    return redirect(url_for('view_cart'))

@app.route('/cart/add_merch/<int:merch_id>', methods=['POST'])
def add_merch_to_cart(merch_id):
    if 'cart' not in session:
        session['cart'] = []
        
    item = {
        'type': 'merch',
        'merch_id': merch_id,
        'quantity': 1 # Simplified for now
    }
    
    cart = session['cart']
    cart.append(item)
    session['cart'] = cart
    
    flash('Item added to cart!', 'success')
    return redirect(url_for('view_cart'))

@app.route('/cart')
def view_cart():
    cart = session.get('cart', [])
    cart_items = []
    grand_total = 0
    
    conn = get_db_connection()
    try:
        for item in cart:
            if item.get('type') == 'merch':
                 merch = conn.execute("SELECT Name, Price, Image_Path FROM MERCHANDISE WHERE Merch_ID=?", (item['merch_id'],)).fetchone()
                 if merch:
                     total = merch['Price'] * item['quantity']
                     cart_items.append({
                         'type': 'merch',
                         'name': merch['Name'],
                         'details': f"Qty: {item['quantity']}",
                         'total_price': total,
                         'image': merch['Image_Path']
                     })
                     grand_total += total
            else:
                # Event tickets with seat types
                event_id = item.get('event_id')
                if event_id:
                    event = conn.execute("SELECT Event_Name, Event_Date FROM EVENT WHERE Event_ID=?", (event_id,)).fetchone()
                    
                    seats_info = []
                    item_total = 0
                    
                    # Handle seat_types format (quantity-based selection)
                    if item.get('seat_types') and len(item['seat_types']) > 0:
                        for type_id, quantity in item['seat_types'].items():
                            seat_type = conn.execute("SELECT Type_Name, Price FROM SEAT_TYPE WHERE Type_ID=?", (type_id,)).fetchone()
                            if seat_type:
                                seats_info.append(f"{quantity}x {seat_type['Type_Name']}")
                                item_total += seat_type['Price'] * quantity
                    # Handle seat_ids format (specific seat selection from chart)
                    elif item.get('seat_ids') and len(item['seat_ids']) > 0:
                        for sid in item['seat_ids']:
                            seat = conn.execute("SELECT S.Seat_Number, ST.Price FROM SEAT S JOIN SEAT_TYPE ST ON S.Type_ID=ST.Type_ID WHERE S.Seat_ID=?", (sid,)).fetchone()
                            if seat:
                                seats_info.append(f"{seat['Seat_Number']}")
                                item_total += seat['Price']
                    
                    if item.get('promo_code'):
                        promo = conn.execute("SELECT Discount_Percent FROM PROMO_CODE WHERE Code=?", (item['promo_code'],)).fetchone()
                        if promo:
                            item_total = item_total * (1 - promo['Discount_Percent']/100)
                    
                    cart_items.append({
                        'type': 'event',
                        'name': event['Event_Name'],
                        'details': f"Seats: {', '.join(seats_info)}",
                        'date': event['Event_Date'],
                        'total_price': item_total
                    })
                    grand_total += item_total
    finally:
        conn.close()
    
    # Calculate Discount
    discount_amount = 0
    final_total = grand_total
    promo_code = session.get('promo_code')
    promo_details = None
    
    if promo_code:
        promo_data = validate_promo_code(promo_code)
        if promo_data:
            promo_details = promo_data
            final_total = apply_promo_to_total(grand_total, promo_data)
            discount_amount = grand_total - final_total
        else:
            # Code invalid or expired
            session.pop('promo_code', None)
            
    return render_template('public/cart.html', cart_items=cart_items, grand_total=grand_total, 
                           discount_amount=discount_amount, final_total=final_total, 
                           promo_code=promo_code, promo_details=promo_details)

@app.route('/cart/apply_promo', methods=['POST'])
def apply_cart_promo():
    code = request.form.get('promo_code')
    if not code:
        session.pop('promo_code', None)
        flash('Promo code removed.', 'info')
        return redirect(url_for('view_cart'))
        
    promo = validate_promo_code(code)
    if promo:
        session['promo_code'] = code
        flash(f"Promo code '{code}' applied! {promo['Discount_Percent']}% off.", 'success')
    else:
        session.pop('promo_code', None)
        flash('Invalid or expired promo code.', 'error')
        
    return redirect(url_for('view_cart'))

@app.route('/cart/remove/<int:index>')
def remove_from_cart(index):
    cart = session.get('cart', [])
    if 0 <= index < len(cart):
        del cart[index]
        session['cart'] = cart
        flash('Item removed.', 'success')
    return redirect(url_for('view_cart'))

@app.route('/checkout', methods=['POST'])
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login', next=url_for('view_cart')))
        
    cart = session.get('cart', [])
    if not cart:
        flash('Cart is empty.', 'error')
        return redirect(url_for('index'))
    
    # Redirect to payment selection page
    return redirect(url_for('payment_selection'))

@app.route('/payment/select')
def payment_selection():
    if 'user_id' not in session: return redirect(url_for('login'))
    if not session.get('cart'): return redirect(url_for('index'))
    return render_template('student/payment_selection.html')

@app.route('/payment/at_event', methods=['POST'])
def payment_at_event():
    return process_checkout(payment_method='Pay at Event', payment_data=None)

@app.route('/payment/online')
def payment_online():
    if 'user_id' not in session: return redirect(url_for('login'))
    if not session.get('cart'): return redirect(url_for('index'))
    return render_template('student/payment_online.html')

@app.route('/payment/process_online', methods=['POST'])
def process_online_payment():
    payment_data = {
        'card_name': request.form.get('card_name'),
        'card_number': request.form.get('card_number'),
        'csv': request.form.get('csv'),
        'pin': request.form.get('pin')
    }
    error = card_error(payment_data)
    if error:
        flash(error, 'error')
        return redirect(url_for('payment_online'))
    return process_checkout(payment_method='Online', payment_data=payment_data)

def card_error(data):
    """What is wrong with the card details, or None. Spaces in the card number are allowed."""
    data['card_number'] = (data['card_number'] or '').replace(' ', '')
    for field, digits, label in [('card_number', 16, 'The card number'),
                                 ('csv', 3, 'The security code'), ('pin', 4, 'The PIN')]:
        if not re.fullmatch(f'[0-9]{{{digits}}}', data[field] or ''):
            return f'{label} must be {digits} digits.'
    if not (data['card_name'] or '').strip():
        return 'Enter the card holder name.'
    return None

def process_checkout(payment_method, payment_data=None):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    cart = session.get('cart', [])
    if not cart:
        flash('Cart is empty.', 'error')
        return redirect(url_for('index'))
        
    success_count = 0
    conn = get_db_connection() # Need connection for manual logging if needed
    
    # Separate items
    event_items = [i for i in cart if i.get('type') == 'event' or 'event_id' in i]
    merch_items = [i for i in cart if i.get('type') == 'merch']
    
    # Determine Status based on payment method
    booking_payment_status = 'Successful' if payment_method == 'Online' else 'Pending'
    
    # Process Events
    for item in event_items:
        seat_data = item.get('seat_types', {})
        if not seat_data and 'seat_ids' in item: seat_data = {} 
        
        # Check seat availability before booking
        if seat_data:
            success, error_msg = check_seat_availability(item['event_id'], seat_data)
            if not success:
                flash(f"Booking failed: {error_msg}", 'error')
                conn.close()
                return redirect(url_for('view_cart'))
             
        booking_id = create_booking_with_details(
            session['user_id'], 
            item['event_id'], 
            seat_data, 
            session.get('promo_code') or item.get('promo_code'), 
            item.get('transport_id'),
            item.get('seat_ids', [])  # Pass seat_ids for specific seat selections
        )
        
        if booking_id:
            success_count += 1
            # Update Payment Status if needed (create_booking defaults to Pending usually)
            if booking_payment_status == 'Successful':
                conn.execute("UPDATE BOOKING SET Payment_Status='Successful' WHERE Booking_ID=?", (booking_id,))
                conn.commit()
                
                # Save Payment Details if Online
                if payment_data:
                    conn.execute("""
                        INSERT INTO ONLINE_PAYMENT_LOG (Booking_ID, User_ID, Card_Number, CSV, Pin_Code, Card_Name)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (booking_id, session['user_id'], payment_data['card_number'][-4:], '', '', payment_data['card_name']))
                    conn.commit()

            # Notification
            link = url_for('view_booking_tickets', booking_id=booking_id)
            status_msg = "Paid Online" if payment_method == 'Online' else "Pay at Event"
            msg = f"Booking confirmed ({status_msg}) for event ID {item['event_id']}. <a href='{link}' style='color: var(--primary-color); font-weight: bold;'>View Tickets & QR Codes</a>"
            create_notification(session['user_id'], msg)
            
    # Process Merch
    if merch_items:
        order_list = []
        for m in merch_items:
             price_row = conn.execute("SELECT Price FROM MERCHANDISE WHERE Merch_ID=?", (m['merch_id'],)).fetchone()
             if price_row:
                 order_list.append({'merch_id': m['merch_id'], 'quantity': m['quantity'], 'price': price_row['Price']})
        
        if order_list:
            if create_merch_order(session['user_id'], order_list):
                success_count += len(merch_items)
                create_notification(session['user_id'], "Merchandise order placed successfully.")
    
    conn.close()

    if success_count == len(cart):
        session.pop('cart', None)
        flash('Checkout successful! Tickets/Items confirmed.', 'payment')
        return redirect(url_for('dashboard'))
    elif success_count > 0:
        session.pop('cart', None) 
        flash('Partial success. Some items were processed.', 'warning')
        return redirect(url_for('dashboard'))
    else:
        flash('Checkout failed.', 'error')
        return redirect(url_for('view_cart'))

# --- Merch Routes ---

@app.route('/shop')
def shop():
    merch_data = get_all_merch()
    # If no items, ensure items is empty list (it returns [] from db usually)
    return render_template('public/merch_catalog.html', items=merch_data['rows'])

# --- Invoice Route ---
def may_view_booking(booking_id):
    """A booking belongs to the student who made it; admins may also see it."""
    conn = get_db_connection()
    booking = conn.execute("SELECT User_ID FROM BOOKING WHERE Booking_ID=?", (booking_id,)).fetchone()
    conn.close()
    return bool(booking) and (booking['User_ID'] == session['user_id'] or session['role_id'] == 3)

@app.route('/invoice/<int:booking_id>')
@login_required
def view_invoice(booking_id):
    
    if not may_view_booking(booking_id):
        return "Access denied", 403
        
    data = get_invoice_details(booking_id)
    if not data: return "Invoice not found", 404
    
    return render_template('public/invoice.html', booking=data['booking'], items=data['items'])

# --- Event Team Routes ---

@app.route('/organizer/event/<int:event_id>/team', methods=['GET'])
@organizer_required
def event_team(event_id):
    
    # Check ownership
    event = get_event_by_id_and_organizer(event_id, session['user_id'])
    if not event:
        flash('Event not found or access denied.', 'error')
        return redirect(url_for('dashboard'))
        
    team = get_event_team_members(event_id)
    search_results = []
    
    query = request.args.get('q')
    if query:
        search_results = search_users_for_assignment(query)
        
    return render_template('organizer/team_management.html', event=event, team=team, search_results=search_results, query=query)

@app.route('/organizer/event/<int:event_id>/assign_task', methods=['POST'])
@organizer_required
def assign_task(event_id):
    
    # Check ownership (simple verification via fetching event again or assuming if they have ID they can try - security best practice is to verify)
    event = get_event_by_id_and_organizer(event_id, session['user_id'])
    if not event: return redirect(url_for('dashboard'))
    
    user_email = request.form.get('user_email')
    task_name = request.form.get('task_name')
    description = request.form.get('description')
    
    success, msg = add_volunteer_task_by_email(event_id, user_email, task_name, description)
    
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'error')
        
    return redirect(url_for('event_team', event_id=event_id))

# --- Refund Routes ---

@app.route('/request_refund/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def request_refund(booking_id):
    
    # We should probably fetch booking details to show user
    # Simplified for now: just the form
    if request.method == 'POST':
        reason = request.form.get('reason')
        success, msg = create_refund_request(booking_id, session['user_id'], reason)
        if success:
            flash(msg, 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(msg, 'error')
            
    return render_template('public/refund_request.html', booking_id=booking_id)

@app.route('/admin/refunds', methods=['GET'])
@admin_required
def admin_refunds():
    
    refunds = get_pending_refunds()
    return render_template('admin/admin_refunds.html', refunds=refunds)

@app.route('/admin/refund/process/<int:request_id>/<status>')
@admin_required
def process_refund_request(request_id, status):
    
    if status not in ['Approved', 'Rejected']:
        flash('Invalid status.', 'error')
        return redirect(url_for('admin_refunds'))
        
    if process_refund(request_id, status):
        flash(f'Refund request {status}.', 'success')
    else:
        flash('Error processing refund request.', 'error')
        
    return redirect(url_for('admin_refunds'))

@app.route('/shop/item/<int:merch_id>')
def merch_details(merch_id):
    item = get_merch_details(merch_id)
    if not item:
        flash('Item not found.', 'error')
        return redirect(url_for('shop'))
    return render_template('public/merch_details.html', item=item)

@app.route('/tickets/booking/<int:booking_id>')
@login_required
def view_booking_tickets(booking_id):
    if not may_view_booking(booking_id):
        return "Access denied", 403

    tickets = get_tickets_by_booking(booking_id)
    if not tickets:
        flash('Tickets not found.', 'error')
        return redirect(url_for('dashboard'))
        
    return render_template('student/view_tickets.html', tickets=tickets)



@app.route('/qrcode_img/<code_str>')
def qrcode_img(code_str):
    img = qrcode.make(code_str)
    buf = BytesIO()
    img.save(buf)
    buf.seek(0)
    return send_file(buf, mimetype='image/png')

# --- Volunteer Routes ---

@app.route('/volunteer/opportunities')
@login_required
def volunteer_opportunities():
        
    tasks = get_available_volunteer_tasks()
    return render_template('student/volunteer_opportunities.html', tasks=tasks)

@app.route('/loyalty')
@login_required
def loyalty_program():
        
    stats = get_user_loyalty_level(session['user_id'])
    return render_template('student/loyalty.html', loyalty_stats=stats)



@app.route('/shop/buy/<int:merch_id>', methods=['POST'])
@login_required
def buy_merch(merch_id):
    
    # Simplified: Direct buy 1 item
    # In real app, add to cart. Here, instant order for simplicity relative to "Merch Catalog" task
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM MERCHANDISE WHERE Merch_ID=?", (merch_id,)).fetchone()
    conn.close()
    
    if item and item['Stock_Quantity'] > 0:
        order_item = {'merch_id': merch_id, 'price': item['Price'], 'quantity': 1}
        if create_merch_order(session['user_id'], [order_item]):
            create_notification(session['user_id'], f"Order placed for {item['Name']}")
            flash(f"Successfully ordered {item['Name']}!", 'success')
            return redirect(url_for('user_orders'))
    
    flash("Failed to place order.", 'error')
    return redirect(url_for('shop'))

@app.route('/orders')
@login_required
def user_orders():
    orders = get_user_orders(session['user_id'])
    return render_template('student/user_orders.html', orders=orders)

@app.route('/orders/<int:order_id>')
@login_required
def order_details(order_id):
    order, items = get_order_details(order_id)
    if not order or order['User_ID'] != session['user_id']:
         return redirect(url_for('user_orders'))
    return render_template('student/order_details.html', order=order, items=items)

# --- Social Routes ---

@app.route('/notifications')
@login_required
def notifications():
    notifs = get_user_notifications(session['user_id'])
    # Mark all as read when visited
    for n in notifs:
        if not n['Is_Read']:
            mark_notification_read(n['Notif_ID'])
    return render_template('student/notifications.html', notifs=notifs)

@app.route('/event/<int:event_id>/comment', methods=['POST'])
@login_required
def post_comment(event_id):
    
    comment_text = request.form.get('comment')
    rating = request.form.get('rating', 0)
    
    if comment_text:
        add_event_comment(event_id, session['user_id'], comment_text, rating)
        
        # Notify Organizer
        event = get_event_details(event_id)
        if event and event['Organizer_ID']:
             msg = f"New feedback for '{event['Event_Name']}': {rating} stars"
             create_notification(event['Organizer_ID'], msg)
             
        flash('Thank you for your feedback! Rating submitted.', 'success')
    
    # Check where request came from - if dashboard, redirect there
    if 'dashboard' in request.referrer:
        return redirect(url_for('dashboard'))
    return redirect(url_for('event_details', event_id=event_id))

# Context Processor for Notifications Count
@app.context_processor
def inject_notifications():
    if 'user_id' in session:
        conn = get_db_connection()
        count = conn.execute("SELECT COUNT(*) FROM NOTIFICATION WHERE User_ID = ? AND Is_Read = 0", (session['user_id'],)).fetchone()[0]
        conn.close()
        return dict(unread_notifs=count)
    return dict(unread_notifs=0)

# --- Extras Routes ---

@app.route('/api/validate_promo', methods=['POST'])
def validate_promo():
    code = request.json.get('code')
    promo = validate_promo_code(code)
    if promo:
        return jsonify({'valid': True, 'discount': promo['Discount_Percent']})
    return jsonify({'valid': False})

# --- Sponsor Routes ---

@app.route('/sponsor/login', methods=['GET', 'POST'])
def sponsor_login():
    if request.method == 'POST':
        name = request.form['name']
        website = request.form.get('website')
        
        sponsor_id = register_sponsor(name, website)
        if sponsor_id:
            session['sponsor_id'] = sponsor_id
            session['sponsor_name'] = name
            return redirect(url_for('sponsor_events'))
        else:
            flash('Error signing in. Please try again.', 'error')
            
    return render_template('sponsor/sponsor_login.html')

@app.route('/sponsor/events')
def sponsor_events():
    if 'sponsor_id' not in session:
        return redirect(url_for('sponsor_login'))
        
    events = get_events_for_sponsor(session['sponsor_id'])
    return render_template('sponsor/sponsor_events.html', events=events)

@app.route('/sponsor/link/<int:event_id>', methods=['POST'])
def sponsor_event(event_id):
    if 'sponsor_id' not in session:
        return redirect(url_for('sponsor_login'))
        
    level = request.form.get('level', 'Bronze')
    if add_event_sponsorship(event_id, session['sponsor_id'], level):
        flash('Sponsorship confirmed! Thank you for your support.', 'success')
        
        # Notify Organizer
        event = get_event_details(event_id)
        if event and 'Organizer_ID' in event.keys():
             msg = f"New Sponsor! {session['sponsor_name']} has sponsored '{event['Event_Name']}' ({level} Level)."
             create_notification(event['Organizer_ID'], msg)
        elif event and 'Organizer_ID' not in event.keys(): # Fallback if Row object behaves differently than dict
             # In sqlite3.Row accessing by index is safer if keys() not available, but keys() should be there.
             # Or just access directly, if it fails it fails.
             # But 'Organizer_ID' is definitely in the query now.
             msg = f"New Sponsor! {session['sponsor_name']} has sponsored '{event['Event_Name']}' ({level} Level)."
             create_notification(event['Organizer_ID'], msg)
    else:
        flash('Error processing sponsorship.', 'error')
        
    return redirect(url_for('sponsor_events'))

@app.route('/sponsor/logout')
def sponsor_logout():
    session.pop('sponsor_id', None)
    session.pop('sponsor_name', None)
    return redirect(url_for('index'))

CHECKIN_MESSAGES = {
    'accepted': 'Ticket accepted',
    'used': 'Ticket already used',
    'cancelled': 'Ticket cancelled',
    'invalid': 'Invalid ticket',
    'denied': "Access denied. This ticket is for another organizer's event.",
}

@app.route('/verify_ticket', methods=['GET', 'POST'])
@organizer_required
def verify_ticket():
    ticket = None
    if request.method == 'POST':
        code = request.form['ticket_code'].strip()
        outcome = check_in_ticket(code, session['user_id'])
        if outcome == 'accepted':
            ticket = verify_ticket_code(code)
        flash(CHECKIN_MESSAGES[outcome], 'ticket' if ticket else 'error')
    return render_template('organizer/verify_ticket.html', ticket=ticket)

# --- Organizer/Admin Routes ---



@app.route('/create_event', methods=['GET', 'POST'])
@organizer_required
def create_event():
        
    if request.method == 'POST':
        poster_path = None
        if 'poster_image' in request.files:
            file = request.files['poster_image']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                poster_path = f'uploads/{filename}'

        # Get form data
        venue_id = request.form.get('venue_id')
        if not venue_id:
            venue_id = None
            
        vip_price = request.form.get('vip_price', 0)
        general_price = request.form.get('general_price', 0)
        
        # Validate Conflict (Query 49)
        if venue_id:
             conflict = check_event_conflict(venue_id, request.form['date'], request.form['start_time'], request.form['end_time'])
             if conflict:
                 flash(f"Scheduling Conflict: Venue is already booked for '{conflict}'.", 'error')
                 return render_template('organizer/create_event.html', categories=get_all_categories(), venues=get_all_venues())

        # Collect Speaker Info (List)
        speaker_info = []
        sp_fnames = request.form.getlist('speaker_fname[]')
        sp_lnames = request.form.getlist('speaker_lname[]')
        sp_emails = request.form.getlist('speaker_email[]')
        
        for i, fname in enumerate(sp_fnames):
            if fname.strip():
                lname = sp_lnames[i] if i < len(sp_lnames) else ''
                email = sp_emails[i] if i < len(sp_emails) else ''
                speaker_info.append({
                    'first_name': fname,
                    'last_name': lname,
                    'email': email
                })
        
        # Helper for checkbox
        allow_speaker_apps = 1 if request.form.get('allow_speaker_apps') else 0
            
        # Collect Volunteer Tasks
        volunteer_tasks = []
        task_names = request.form.getlist('volunteer_task_name[]')
        task_descs = request.form.getlist('volunteer_task_desc[]')
        
        for i, name in enumerate(task_names):
            if name.strip():
                desc = task_descs[i] if i < len(task_descs) else ''
                volunteer_tasks.append({'name': name, 'description': desc})

        event_id = create_new_event(
            request.form['event_name'], 
            request.form['description'], 
            request.form['date'], 
            request.form['start_time'], 
            request.form['end_time'], 
            request.form['venue_type'], 
            request.form.get('address') or request.form.get('location'), 
            request.form.get('online_link'), 
            session['user_id'], 
            request.form['category_id'],
            poster_path,
            venue_id,
            vip_price,
            general_price,
            speaker_info,
            volunteer_tasks,
            request.form.get('cert_style', 'Modern'),
            request.form.get('cert_color', '#000000'),
            allow_speaker_apps
        )

        if event_id:
            # Generate Seats if Physical
            if request.form['venue_type'] == 'Physical' and venue_id:
                generate_event_seats(event_id)
                
            flash('Event created successfully! Pending admin approval.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Error creating event.', 'error')
            
    return render_template('organizer/create_event.html', categories=get_all_categories(), venues=get_all_venues())

@app.route('/organizer/manage/<int:event_id>')
@organizer_required
def manage_event(event_id):
    
    # Verify ownership
    event = get_event_by_id_and_organizer(event_id, session['user_id'])
    if not event:
        flash('Event not found or access denied.', 'error')
        return redirect(url_for('dashboard'))
        
    attendees = get_event_attendees(event_id)
    volunteers = get_event_volunteers(event_id)
    return render_template('organizer/manage_event.html', event=event, attendees=attendees, volunteers=volunteers)

@app.route('/organizer/event/<int:event_id>/add_volunteer', methods=['POST'])
@organizer_required
def add_volunteer_route(event_id):
        
    # Verify ownership
    event = get_event_by_id_and_organizer(event_id, session['user_id'])
    if not event:
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))

    email = request.form['email']
    task_name = request.form['task_name']
    description = request.form.get('description', '')
    
    success, msg = add_volunteer_task_by_email(event_id, email, task_name, description)
    if success:
        flash(msg, 'success')
        # Notify user (we need to get user_id from email again or trust db function handled it? 
        # Actually db function didn't notify. Let's rely on db return or re-fetch.
        # For simplicity, we trust the add_volunteer_task_by_email handled the logic but NOT the notification.
        # Ideally we should notify. Let's do a quick lookup to notify.
        conn = get_db_connection()
        user = conn.execute("SELECT User_ID FROM USER WHERE Email=?", (email,)).fetchone()
        conn.close()
        if user:
            create_notification(user['User_ID'], f"You have been assigned a volunteer task: {task_name} for event '{event['Event_Name']}'")
    else:
        flash(msg, 'error')
        
    return redirect(url_for('manage_event', event_id=event_id))

@app.route('/organizer/export/<int:event_id>')
@organizer_required
def export_attendees(event_id):
        
    # Verify ownership
    event = get_event_by_id_and_organizer(event_id, session['user_id'])
    if not event:
        return redirect(url_for('dashboard'))
        
    attendees = get_event_attendees(event_id)
    
    # Generate CSV
    import csv
    from io import StringIO
    from werkzeug.wrappers import Response
    
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['First Name', 'Last Name', 'Email', 'Ticket Code', 'Booking Date'])
    for a in attendees:
        cw.writerow([a['First_Name'], a['Last_Name'], a['Email'], a['Ticket_Code'], a['Booking_Date']])
        
    output = si.getvalue()
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=attendees_{event_id}.csv"}
    )

@app.route('/organizer/analytics')
@organizer_required
def organizer_analytics():
    
    stats = get_organizer_analytics(session['user_id'])
    return render_template('organizer/organizer_analytics.html', stats=stats)

@app.route('/organizer/operations')
@organizer_required
def organizer_operations():
    # Organizer ops might not need pagination or use similar struct
    # For now leaving as is or updating if needed.
    # The user asked for "Operations & Analytics", usually implies Admin Ops. 
    # But if Organizer has it, I should update too.
    # But get_organizer_ops_reports doesn't have pagination updated.
    # Sticking to Admin for now.
    reports = get_organizer_ops_reports(session['user_id'])
    return render_template('organizer/organizer_ops.html', reports=reports)

@app.route('/admin/users')
@admin_required
def admin_users(): 
    result = get_all_users()
    users = result['rows'] if isinstance(result, dict) else result
    return render_template('admin/admin_users.html', users=users)

@app.route('/admin/finance')
@admin_required
def admin_finance():
    page_trans = request.args.get('page_trans', 1, type=int)
    page_inv = request.args.get('page_inv', 1, type=int)
    finance = get_admin_financials(page_trans=page_trans, page_inv=page_inv)
    return render_template('admin/admin_finance.html', finance=finance)

@app.route('/admin/events')
@admin_required
def admin_events(): 
    view_mode = request.args.get('view', 'pending')
    
    if view_mode == 'all':
        result = get_all_events_admin()
    else:
        result = get_pending_events()
        
    events = result['rows'] if isinstance(result, dict) else result
    return render_template('admin/admin_events.html', events=events, view_mode=view_mode)

@app.route('/admin/ops-analytics')
@admin_required
def admin_ops_analytics():
    page_bus = request.args.get('page_bus', 1, type=int)
    page_scan = request.args.get('page_scan', 1, type=int)
    analytics = get_operations_analytics(page_bus=page_bus, page_scan=page_scan)
    return render_template('admin/admin_ops_analytics.html', analytics=analytics)

@app.route('/admin/qa')
@admin_required
def admin_qa():
    page_seat = request.args.get('page_seat', 1, type=int)
    page_cat = request.args.get('page_cat', 1, type=int)
    page_cert = request.args.get('page_cert', 1, type=int)
    page_vol = request.args.get('page_vol', 1, type=int)
    qa = get_qa_metrics(page_seat=page_seat, page_cat=page_cat, page_cert=page_cert, page_vol=page_vol)
    return render_template('admin/admin_qa.html', qa=qa)

@app.route('/admin/generate_certificate', methods=['POST'])
@admin_required
def generate_certificate():
    
    user_id = request.form.get('user_id')
    event_id = request.form.get('event_id')
    # Booking ID might be None for volunteers
    
    if user_id and event_id:
        conn = get_db_connection()
        try:
            # Get event name for certificate title
            event = conn.execute("SELECT Event_Name FROM EVENT WHERE Event_ID = ?", (event_id,)).fetchone()
            
            # Check if volunteer
            volunteer_task = get_volunteer_task_details(user_id, event_id)
            if volunteer_task:
                title = f"Certificate of Volunteering - {event['Event_Name']}"
                msg_body = f"Thank you for your help with {volunteer_task['Task_Name']}!"
            else:
                title = f"Certificate of Attendance - {event['Event_Name']}"
                msg_body = "Thanks for attending!"

            # Insert first to get ID
            cursor = conn.execute("""
                INSERT INTO CERTIFICATE (User_ID, Event_ID, Title, File_Path, Issued_Date)
                VALUES (?, ?, ?, 'temp', DATE('now'))
            """, (user_id, event_id, title))
            cert_id = cursor.lastrowid
            
            # Update File Path with correct ID
            cert_url = url_for('view_certificate_by_id', cert_id=cert_id)
            conn.execute("UPDATE CERTIFICATE SET File_Path = ? WHERE Cert_ID = ?", (cert_url, cert_id))
            
            conn.commit()
            
            # Notify the user
            create_notification(int(user_id), f"🎉 Your certificate for '{event['Event_Name']}' is ready! {msg_body}")
            
            flash('Certificate generated successfully!', 'certificate')
        except Exception as e:
            print(f"Certificate generation error: {e}")
            flash('Error generating certificate.', 'error')
        finally:
            conn.close()
    else:
        flash('Missing user or event information.', 'error')
    
    return redirect(url_for('admin_qa'))

@app.route('/admin/event/approve/<int:event_id>', methods=['POST'])
def approve_event_route(event_id):
    if approve_event(event_id): flash('Approved', 'success')
    return redirect(url_for('admin_events'))

@app.route('/admin/reports')
@admin_required
def admin_reports(): return render_template('admin/admin_reports.html', stats=get_admin_reports())

@app.route('/admin/transport')
@admin_required
def admin_transport(): 
    page = request.args.get('page', 1, type=int)
    transport = get_all_transport(page=page, per_page=10)
    
    # Get all approved events for the dropdown
    conn = get_db_connection()
    events = conn.execute("""
        SELECT Event_ID, Event_Name, Event_Date 
        FROM EVENT 
        WHERE Status IN ('Upcoming', 'Approved')
        ORDER BY Event_Date DESC
    """).fetchall()
    conn.close()
    
    return render_template('admin/admin_transport.html', transport=transport, events=events)

@app.route('/admin/transport/create', methods=['POST'])
@admin_required
def create_transport():
    if create_transport_record(
        request.form['event_id'], 
        request.form['driver_name'], 
        request.form['vehicle_number'], 
        request.form['capacity'], 
        request.form['route_info']
    ):
        flash('Transport added successfully.', 'success')
    else:
        flash('Failed to add transport.', 'error')
    return redirect(url_for('admin_transport'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/volunteer/signup/<int:task_id>', methods=['POST'])
@login_required
def volunteer_signup(task_id):
    """Handle volunteer task sign-up"""
    user_id = session['user_id']
    
    conn = get_db_connection()
    try:
        # Check if task exists and is open
        task = conn.execute("SELECT * FROM VOLUNTEER_TASK WHERE Task_ID = ?", (task_id,)).fetchone()
        
        if not task:
            flash('Task not found.', 'error')
            return redirect(url_for('volunteer_opportunities'))
        
        if task['Status'] != 'Open':
            flash('This task is no longer available.', 'error')
            return redirect(url_for('volunteer_opportunities'))
        
        # Assign task to user
        conn.execute("""
            UPDATE VOLUNTEER_TASK 
            SET Assigned_User_ID = ?, Status = 'Assigned' 
            WHERE Task_ID = ?
        """, (user_id, task_id))
        conn.commit()
        
        flash(f'Successfully signed up for: {task["Task_Name"]}!', 'volunteer')
        
    except sqlite3.Error as e:
        flash('Failed to sign up for task. Please try again.', 'error')
        print(f"Volunteer signup error: {e}")
    finally:
        conn.close()
    
    return redirect(url_for('volunteer_opportunities'))




@app.route('/organizer/event/<int:event_id>/update_certificate', methods=['POST'])
@organizer_required
def update_event_certificate_settings(event_id):
        
    # Verify ownership
    event = get_event_by_id_and_organizer(event_id, session['user_id'])
    if not event:
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))

    style = request.form.get('certificate_style')
    color = request.form.get('certificate_color')
    
    conn = get_db_connection()
    try:
        conn.execute("UPDATE EVENT SET Certificate_Style=?, Certificate_Color=? WHERE Event_ID=?", (style, color, event_id))
        conn.commit()
        flash('Certificate settings updated!', 'success')
    except Exception as e:
        print(f"Update error: {e}")
        flash('Failed to update settings.', 'error')
    finally:
        conn.close()
        
    return redirect(url_for('manage_event', event_id=event_id))


# --- Speaker Application Routes ---

@app.route('/speaker-opportunities')
def speaker_opportunities():
    # Filter by "Call for Speakers Open"
    events_data = get_speaker_opportunity_events()
    return render_template('public/speaker_opportunities.html', events=events_data['rows'])

@app.route('/event/<int:event_id>/speaker_apply', methods=['GET'])
def speaker_apply_page(event_id):
    if 'user_id' not in session:
        return redirect(url_for('login', next=request.url))
        
    event = get_event_details(event_id)
    if not event:
        return redirect(url_for('index'))
        
    user = get_user_profile(session['user_id']) # Ensure we have latest profile info
    # Need user bio from DB? get_user_profile returns row.
    # We might need to fetch BIO specifically if get_user_profile doesn't have it.
    # Default get_user_profile query selects First, Last, Phone, Email, Role.
    # Let's fix that or fetch specifically.
    
    # Actually, let's just fetch everything for the form
    conn = get_db_connection()
    user_full = conn.execute("SELECT * FROM USER WHERE User_ID=?", (session['user_id'],)).fetchone()
    conn.close()
    
    return render_template('public/speaker_apply.html', event=event, user=user_full)

@app.route('/delete_event/<int:event_id>', methods=['POST'])
def delete_event_route(event_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    event = get_event_details(event_id)
    if not event:
        flash('Event not found.', 'error')
        return redirect(url_for('dashboard'))
        
    # Permission Check
    is_admin = session.get('role_id') == 3
    is_organizer = session.get('role_id') == 2
    is_owner = event['Organizer_ID'] == session['user_id']
    
    if not (is_admin or (is_organizer and is_owner)):
        flash('Unauthorized action.', 'error')
        return redirect(url_for('dashboard'))
        
    if delete_event(event_id):
        flash(f"Event '{event['Event_Name']}' deleted successfully.", 'success')
    else:
        flash('Failed to delete event. Please try again.', 'error')
        
    return redirect(url_for('dashboard'))

@app.route('/event/<int:event_id>/speaker_apply/submit', methods=['POST'])
def submit_speaker_application(event_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    bio = request.form.get('bio')
    message = request.form.get('message')
    cv_file = request.files.get('cv')
    
    cv_path = None
    if cv_file and cv_file.filename:
        filename = secure_filename(f"cv_{session['user_id']}_{event_id}_{cv_file.filename}")
        cv_path = os.path.join(app.config['UPLOAD_FOLDER'], 'cvs', filename)
        # Ensure dir exists
        os.makedirs(os.path.dirname(cv_path), exist_ok=True)
        cv_file.save(cv_path)
        # Store relative path
        cv_path = f"uploads/cvs/{filename}"

    if create_speaker_application(session['user_id'], event_id, bio, cv_path, message):
        flash('Application submitted successfully!', 'application')
        
        # Notify Organizer
        event = get_event_details(event_id)
        if event and 'Organizer_ID' in event.keys():
            msg = f"New Speaker Application for '{event['Event_Name']}'"
            create_notification(event['Organizer_ID'], msg)
            
    else:
        flash('Failed to submit application. You may have already applied.', 'error')
        
    return redirect(url_for('event_details', event_id=event_id))

@app.route('/organizer/event/<int:event_id>/applications')
@organizer_required
def view_speaker_applications(event_id):
        
    applications = get_event_speaker_applications(event_id)
    return render_template('organizer/speaker_applications.html', applications=applications, event_id=event_id)

@app.route('/organizer/application/<int:app_id>/decide', methods=['POST'])
@organizer_required
def decide_speaker_application(app_id):
    
    status = request.form.get('status') # Approved / Rejected
    if update_speaker_application_status(app_id, status):
        flash(f'Application {status}.', 'success')
        
        # Notify Applicant
        conn = get_db_connection()
        app_row = conn.execute("SELECT User_ID, Event_ID FROM SPEAKER_APPLICATION WHERE Application_ID=?", (app_id,)).fetchone()
        if app_row:
             event = conn.execute("SELECT Event_Name FROM EVENT WHERE Event_ID=?", (app_row['Event_ID'],)).fetchone()
             msg = f"Your speaker application for '{event['Event_Name']}' has been {status}."
             create_notification(app_row['User_ID'], msg)
        conn.close()
    else:
        flash('Error updating status.', 'error')
        
    return redirect(request.referrer)

# --- Transport Management Routes (Edit/Delete) ---

@app.route('/admin/transport/edit/<int:transport_id>', methods=['GET', 'POST'])
@admin_required
def edit_transport(transport_id):
    if request.method == 'POST':
        event_id = request.form.get('event_id')
        driver_name = request.form.get('driver_name')
        vehicle_number = request.form.get('vehicle_number')
        capacity = request.form.get('capacity')
        route_info = request.form.get('route_info')
        
        if update_transport_record(transport_id, event_id, driver_name, vehicle_number, capacity, route_info):
            flash('Transport updated successfully!', 'success')
            return redirect(url_for('admin_transport'))
        else:
            flash('Error updating transport.', 'error')
    
    # GET request - show edit form
    transport = get_transport_by_id(transport_id)
    if not transport:
        flash('Transport not found.', 'error')
        return redirect(url_for('admin_transport'))
    
    # Get all approved events for the dropdown
    conn = get_db_connection()
    events = conn.execute("""
        SELECT Event_ID, Event_Name, Event_Date 
        FROM EVENT 
        WHERE Status IN ('Upcoming', 'Approved')
        ORDER BY Event_Date DESC
    """).fetchall()
    conn.close()
    
    return render_template('admin/edit_transport.html', transport=transport, events=events)

@app.route('/admin/transport/delete/<int:transport_id>')
@admin_required
def delete_transport(transport_id):
    success, message = delete_transport_record(transport_id)
    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')
    
    return redirect(url_for('admin_transport'))

@app.route('/certificate/<int:cert_id>/download')
@login_required
def download_certificate(cert_id):
    # Fetch details
    conn = get_db_connection()
    # Manual fetch to ensure we get custom columns if helper not fully propagated (or use helper)
    # Using the helper we defined:
    from database import get_certificate_details
    cert = get_certificate_details(cert_id)
    conn.close()
    
    if not cert:
        return "Certificate not found", 404
        
    # Check Verification for User or Admin
    if cert['User_ID'] != session['user_id'] and session['role_id'] != 3:
        return "Access denied", 403
    
    # Generate PDF
    # Landscape A4
    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.add_page()
    
    # Border
    pdf.set_line_width(3)
    pdf.rect(10, 10, 277, 190)
    pdf.set_line_width(1)
    
    # Header
    pdf.set_font("Arial", 'B', 40)
    pdf.set_text_color(25, 25, 112) # Midnight Blue
    pdf.cell(0, 40, "Certificate of Participation", 0, 1, 'C')
    
    pdf.ln(10)
    
    # Presented To
    pdf.set_font("Arial", 'I', 16)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, "This certificate is proudly presented to", 0, 1, 'C')
    
    pdf.ln(10)
    
    # Name
    pdf.set_font("Arial", 'B', 32)
    pdf.set_text_color(0, 0, 0)
    name = f"{cert['First_Name']} {cert['Last_Name']}"
    pdf.cell(0, 20, name, 0, 1, 'C')
    
    pdf.line(70, pdf.get_y(), 227, pdf.get_y()) # Underline
    
    pdf.ln(20)
    
    # For Event
    pdf.set_font("Arial", '', 16)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, "For successfully attending and participating in the event", 0, 1, 'C')
    
    pdf.ln(5)
    
    # Event Name
    pdf.set_font("Arial", 'B', 24)
    pdf.set_text_color(220, 20, 60) # Crimson
    pdf.cell(0, 20, cert['Event_Name'], 0, 1, 'C')
    
    pdf.ln(30)
    
    # Footer: Date and Sig
    pdf.set_font("Arial", '', 14)
    pdf.set_text_color(0, 0, 0)
    
    # Left: Date
    # Calculate Y position
    y_pos = pdf.get_y()
    pdf.text(40, y_pos, f"Date: {cert['Event_Date']}")
    
    # Right: Signature Line
    pdf.line(200, y_pos, 260, y_pos)
    pdf.text(215, y_pos + 5, "Signature")
    
    response = make_response(pdf.output(dest='S').encode('latin-1'))
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=Certificate_{cert_id}.pdf'
    return response

if __name__ == '__main__':
    init_db()
    seed_db()
    app.run(debug=True)
