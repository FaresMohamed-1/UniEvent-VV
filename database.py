import sqlite3
import os
from datetime import datetime
import random
import string
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, 'unievent.db')
SCHEMA_FILE = os.path.join(BASE_DIR, 'database', 'schema.sql')

VENUE_LAYOUTS = {
    'EJUST Grand Auditorium': {
        'capacity': 200,
        'sections': [
            {'prefix': 'A', 'count': 20, 'type': 'VIP', 'price': 150.0},
            {'prefix': 'B', 'count': 20, 'type': 'VIP', 'price': 150.0},
            {'prefix': 'C', 'count': 30, 'type': 'General', 'price': 50.0},
            {'prefix': 'D', 'count': 30, 'type': 'General', 'price': 50.0},
            {'prefix': 'E', 'count': 30, 'type': 'General', 'price': 50.0},
            {'prefix': 'F', 'count': 30, 'type': 'General', 'price': 50.0},
            {'prefix': 'G', 'count': 30, 'type': 'General', 'price': 50.0},
            {'prefix': 'H', 'count': 10, 'type': 'General', 'price': 50.0} # Added to reach 200
        ]
    },
    'EJUST Innovation Convention Center': {
        'capacity': 250,
        'sections': [
            {'prefix': 'V1', 'count': 8, 'type': 'VIP Table', 'price': 200.0},
            {'prefix': 'V2', 'count': 8, 'type': 'VIP Table', 'price': 200.0},
            {'prefix': 'V3', 'count': 8, 'type': 'VIP Table', 'price': 200.0},
            {'prefix': 'GA', 'count': 150, 'type': 'General Seated', 'price': 75.0},
            {'prefix': 'S', 'count': 76, 'type': 'Standing', 'price': 30.0}
        ]
    },
    'EJUST Sports Complex Arena': {
        'capacity': 400,
        'sections': [
            {'prefix': 'N-VIP', 'count': 20, 'type': 'VIP', 'price': 120.0},
            {'prefix': 'N', 'count': 100, 'type': 'North Section', 'price': 60.0},
            {'prefix': 'E', 'count': 90, 'type': 'East Section', 'price': 60.0},
            {'prefix': 'W', 'count': 90, 'type': 'West Section', 'price': 60.0},
            {'prefix': 'S', 'count': 100, 'type': 'South Section', 'price': 60.0}
        ]
    },
    'Alexandria Bay Concert Hall': {
        'capacity': 150,
        'sections': [
            {'prefix': 'O', 'count': 30, 'type': 'Orchestra VIP', 'price': 180.0},
            {'prefix': 'M', 'count': 60, 'type': 'Main Floor', 'price': 100.0},
            {'prefix': 'B', 'count': 60, 'type': 'Balcony', 'price': 80.0}
        ]
    },
    'EJUST Community Hub Center': {
        'capacity': 100,
        'sections': [
            {'prefix': 'V1', 'count': 8, 'type': 'VIP Table', 'price': 100.0},
            {'prefix': 'V2', 'count': 8, 'type': 'VIP Table', 'price': 100.0},
            {'prefix': 'T1', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'T2', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'T3', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'T4', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'T5', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'T6', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'T7', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'T8', 'count': 8, 'type': 'General Table', 'price': 40.0},
            {'prefix': 'R', 'count': 20, 'type': 'Theater Row', 'price': 30.0}
        ]
    }
}

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn

def _hash_readable_passwords(conn):
    """Replace passwords saved as plain text by their hash. Users keep the same password."""
    rows = conn.execute("SELECT User_ID, Password FROM USER WHERE Password NOT LIKE 'scrypt:%' "
                        "AND Password NOT LIKE 'pbkdf2:%'").fetchall()
    for row in rows:
        conn.execute("UPDATE USER SET Password = ? WHERE User_ID = ?",
                     (generate_password_hash(row['Password']), row['User_ID']))

def _erase_stored_card_secrets(conn):
    """Keep only the last four card digits of payments saved by earlier versions."""
    conn.execute("UPDATE ONLINE_PAYMENT_LOG SET Card_Number = substr(Card_Number, -4), "
                 "CSV = '', Pin_Code = ''")

def init_db():

    if not os.path.exists(DB_NAME):
        # Fresh Init
        with get_db_connection() as conn:
            with open(SCHEMA_FILE, 'r') as f:
                try:
                    conn.executescript(f.read())
                    seed_venues(conn) # Seed venues
                    seed_db() # Seed other data
                    print("Database initialized successfully.")
                except sqlite3.Error as e:
                    print(f"An error occurred while initializing the database: {e}")
    else:
        # Migration for existing DB
        print("Migrating database...")
        conn = get_db_connection()
        try:
            # Check if VENUE exists
            conn.execute("SELECT 1 FROM VENUE LIMIT 1")
        except sqlite3.OperationalError:
            print("Creating VENUE table...")
            conn.execute("""
            CREATE TABLE IF NOT EXISTS VENUE (
                Venue_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                Venue_Name TEXT NOT NULL UNIQUE,
                City TEXT,
                Address TEXT,
                Capacity_General INTEGER NOT NULL DEFAULT 0,
                Capacity_VIP INTEGER NOT NULL DEFAULT 0,
                Total_Rows INTEGER DEFAULT 10,
                Total_Columns INTEGER DEFAULT 10
            )
            """)
            # Update EVENT table
            try:
                conn.execute("ALTER TABLE EVENT ADD COLUMN Venue_ID INTEGER REFERENCES VENUE(Venue_ID)")
            except sqlite3.OperationalError: 
                pass # Already exists

        # Check for Row/Col in VENUE (Migration)
        try:
            conn.execute("SELECT Total_Rows FROM VENUE LIMIT 1")
        except sqlite3.OperationalError:
            print("Adding Dimensions to VENUE...")
            try:
                conn.execute("ALTER TABLE VENUE ADD COLUMN Total_Rows INTEGER DEFAULT 10")
                conn.execute("ALTER TABLE VENUE ADD COLUMN Total_Columns INTEGER DEFAULT 10")
            except sqlite3.OperationalError as e:
                print(f"Migration warning: {e}")
                
        seed_venues(conn)

        # Check for Reset Token columns in USER
        try:
            conn.execute("SELECT Reset_Token FROM USER LIMIT 1")
        except sqlite3.OperationalError:
            print("Adding Reset Token columns...")
            try:
                conn.execute("ALTER TABLE USER ADD COLUMN Reset_Token TEXT")
                conn.execute("ALTER TABLE USER ADD COLUMN Token_Expiry DATETIME")
            except sqlite3.OperationalError as e:
                print(f"Migration warning: {e}")


        # Check for Allow_Speaker_Applications in EVENT
        try:
            conn.execute('SELECT Allow_Speaker_Applications FROM EVENT LIMIT 1')
        except sqlite3.OperationalError:
            print('Adding Allow_Speaker_Applications to EVENT...')
            try:
                conn.execute('ALTER TABLE EVENT ADD COLUMN Allow_Speaker_Applications INTEGER DEFAULT 0')
            except sqlite3.OperationalError as e:
                print(f'Migration warning: {e}')
                
        # Check for SPEAKER_APPLICATION table
        try:
            conn.execute('SELECT 1 FROM SPEAKER_APPLICATION LIMIT 1')
        except sqlite3.OperationalError:
            print('Creating SPEAKER_APPLICATION table...')
            try:
                conn.execute("""
                CREATE TABLE SPEAKER_APPLICATION (
                    Application_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                    User_ID INTEGER NOT NULL,
                    Event_ID INTEGER NOT NULL,
                    Bio TEXT,
                    Message TEXT,
                    CV_Path TEXT,
                    Status TEXT DEFAULT 'Pending' CHECK(Status IN ('Pending', 'Approved', 'Rejected')),
                    Application_Date TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (User_ID) REFERENCES USER (User_ID),
                    FOREIGN KEY (Event_ID) REFERENCES EVENT (Event_ID)
                )
                """)
            except sqlite3.OperationalError as e:
                print(f'Migration warning: {e}')

        # Path cleanup migration: Remove 'static/' prefix from existing records
        print("Cleaning up file paths...")
        try:
            conn.execute("UPDATE ORGANIZER_PROFILE SET Logo_Path = REPLACE(Logo_Path, 'static/', '') WHERE Logo_Path LIKE 'static/%'")
            conn.execute("UPDATE USER SET Profile_Picture = REPLACE(Profile_Picture, 'static/', '') WHERE Profile_Picture LIKE 'static/%'")
            conn.execute("UPDATE SPEAKER_APPLICATION SET CV_Path = REPLACE(CV_Path, 'static/', '') WHERE CV_Path LIKE 'static/%'")
            conn.commit()
        except sqlite3.Error as e:
            print(f"Path cleanup migration failed: {e}")



        # Check for Application_Date in SPEAKER_APPLICATION
        try:
            conn.execute('SELECT Application_Date FROM SPEAKER_APPLICATION LIMIT 1')
        except sqlite3.OperationalError:
            print('Adding Application_Date to SPEAKER_APPLICATION...')
            try:
                conn.execute("ALTER TABLE SPEAKER_APPLICATION ADD COLUMN Application_Date TEXT DEFAULT CURRENT_TIMESTAMP")
            except sqlite3.OperationalError:
                pass

        # Check for ORGANIZER_PROFILE table
        try:
            conn.execute('SELECT 1 FROM ORGANIZER_PROFILE LIMIT 1')
        except sqlite3.OperationalError:
            print('Creating ORGANIZER_PROFILE table...')
            conn.execute("""
                CREATE TABLE ORGANIZER_PROFILE (
                    Profile_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                    User_ID INTEGER NOT NULL UNIQUE,
                    Company_Name TEXT,
                    Logo_Path TEXT,
                    Category TEXT,
                    Description TEXT,
                    Website_Link TEXT,
                    FOREIGN KEY (User_ID) REFERENCES USER (User_ID)
                )
            """)
            
        # Check for REFUND_REQUEST table
        try:
            conn.execute('SELECT 1 FROM REFUND_REQUEST LIMIT 1')
        except sqlite3.OperationalError:
            print('Creating REFUND_REQUEST table...')
            conn.execute("""
                CREATE TABLE REFUND_REQUEST (
                    Request_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                    Booking_ID INTEGER NOT NULL,
                    User_ID INTEGER NOT NULL,
                    Reason TEXT,
                    Status TEXT DEFAULT 'Pending' CHECK(Status IN ('Pending', 'Approved', 'Rejected')),
                    Request_Date TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (Booking_ID) REFERENCES BOOKING (Booking_ID),
                    FOREIGN KEY (User_ID) REFERENCES USER (User_ID)
                )
            """)

        _hash_readable_passwords(conn)
        _erase_stored_card_secrets(conn)
        conn.commit()
        conn.close()



def seed_venues(conn):
    venues = [
        ('EJUST Grand Auditorium', 'Alexandria', 'EJUST Campus', 160, 40, 20, 20),
        ('EJUST Innovation Convention Center', 'Alexandria', 'EJUST Campus', 226, 24, 25, 20),
        ('EJUST Sports Complex Arena', 'Alexandria', 'EJUST Campus', 380, 20, 40, 40),
        ('Alexandria Bay Concert Hall', 'Alexandria', 'EJUST Campus', 120, 30, 15, 20),
        ('EJUST Community Hub Center', 'Alexandria', 'EJUST Campus', 84, 16, 12, 12),
        ('Grand Hall', 'Alexandria', 'EJUST Campus', 500, 50, 20, 30),
        ('City Arena', 'Alexandria', 'EJUST Campus', 2000, 200, 30, 40),
        ('Tech Hub Auditorium', 'Alexandria', 'EJUST Campus', 300, 20, 15, 20),
        ('Community Center', 'Alexandria', 'EJUST Campus', 150, 0, 10, 15),
        ('Riverside Pavilion', 'Alexandria', 'EJUST Campus', 400, 40, 20, 20),
        ('Skyline Center', 'Alexandria', 'EJUST Campus', 800, 100, 25, 30),
        ('Ocean View Hotel', 'Alexandria', 'EJUST Campus', 200, 50, 12, 12),
        ('Innovation Lab', 'Alexandria', 'EJUST Campus', 100, 10, 8, 8),
        ('Desert Dome', 'Alexandria', 'EJUST Campus', 1000, 300, 25, 40),
        ('Mountain Retreat', 'Alexandria', 'EJUST Campus', 120, 15, 10, 10),
        ('Seaside Amphitheater', 'Alexandria', 'EJUST Campus', 1500, 150, 30, 50),
        ('Historic Opera House', 'Alexandria', 'EJUST Campus', 800, 100, 20, 30),
        ('Royal Exhibition Center', 'Alexandria', 'EJUST Campus', 2500, 250, 40, 50),
        ('Metropolitan Arts Complex', 'Alexandria', 'EJUST Campus', 600, 60, 25, 25),
        ('Harbor Expo', 'Alexandria', 'EJUST Campus', 1800, 180, 30, 40)
    ]
    for v in venues:
        try:
            # UPSERT: Update details if Venue Name exists
            conn.execute("""
                INSERT INTO VENUE (Venue_Name, City, Address, Capacity_General, Capacity_VIP, Total_Rows, Total_Columns) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(Venue_Name) DO UPDATE SET
                    City=excluded.City,
                    Address=excluded.Address,
                    Capacity_General=excluded.Capacity_General,
                    Capacity_VIP=excluded.Capacity_VIP,
                    Total_Rows=excluded.Total_Rows,
                    Total_Columns=excluded.Total_Columns
            """, v)
        except sqlite3.OperationalError:
             pass 
    conn.commit()

def generate_seats_for_event(conn, event_id, venue_name):
    """Generates detailed seats for a specific venue layout."""
    layout = VENUE_LAYOUTS.get(venue_name)
    if not layout:
        return False
        
    cursor = conn.cursor()
    
    # Track created types to avoid duplicates per event (though types are usually per event)
    # Our schema has SEAT_TYPE linked to Event_ID, so we create fresh types for each event.
    
    for section in layout['sections']:
        # Check if type exists for this event
        cursor.execute("SELECT Type_ID FROM SEAT_TYPE WHERE Event_ID = ? AND Type_Name = ?", (event_id, section['type']))
        row = cursor.fetchone()
        
        if row:
            type_id = row[0]
            # Update quantity
            cursor.execute("UPDATE SEAT_TYPE SET Quantity_Available = Quantity_Available + ? WHERE Type_ID = ?", (section['count'], type_id))
        else:
            cursor.execute("INSERT INTO SEAT_TYPE (Event_ID, Type_Name, Price, Quantity_Available) VALUES (?, ?, ?, ?)",
                           (event_id, section['type'], section['price'], section['count']))
            type_id = cursor.lastrowid
            
        # Generate Seats
        start_num = 1
        # Find next seat number for this prefix if we are appending (e.g. multiple GA sections)
        # But here we loop through sections.
        # If prefix is same, we might want continuous numbering.
        # For simplicity, we'll assume prefixes are distinct OR we check max number.
        
        # Check max number for this prefix in this event
        cursor.execute("SELECT COUNT(*) FROM SEAT WHERE Event_ID = ? AND Seat_Number LIKE ?", (event_id, f"{section['prefix']}%"))
        existing_count = cursor.fetchone()[0]
        start_num = existing_count + 1
        
        for i in range(section['count']):
            seat_num = f"{section['prefix']}{start_num + i}"
            cursor.execute("INSERT INTO SEAT (Event_ID, Seat_Number, Type_ID) VALUES (?, ?, ?)", (event_id, seat_num, type_id))
            
    return True

def seed_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    demo_password = generate_password_hash('pass')
    
    # Check if we have enough users. If so, skip to avoid duplicates/errors
    # Ideally for development we might want to wipe and re-seed, but let's be additive or safe
    cursor.execute("SELECT count(*) FROM USER")
    user_count = cursor.fetchone()[0]
    
    if user_count > 10:
        print("Database appears to be already seeded with users.")
        return

    try:
        # Roles & Categories (Ensure they exist)
        cursor.execute("INSERT OR IGNORE INTO ROLE (Role_ID, Role_Name) VALUES (1, 'Student'), (2, 'Organizer'), (3, 'Admin')")
        categories = ['Academic', 'Social', 'Sports', 'Music', 'Technology', 'Business', 'Art']
        for cat in categories:
             cursor.execute("INSERT OR IGNORE INTO CATEGORY (Category_Name) VALUES (?)", (cat,))
        
        # --- Create Users ---
        
        # 3 Admins
        admins = [
            ('admin@uni.edu', 'Super', 'Admin'),
            ('admin2@uni.edu', 'System', 'Manager'),
            ('admin3@uni.edu', 'Content', 'Moderator')
        ]
        for email, first, last in admins:
            cursor.execute("INSERT OR IGNORE INTO USER (Role_ID, Email, Password, First_Name, Last_Name) VALUES (3, ?, ?, ?, ?)", (email, demo_password, first, last))

        # 10 Organizers
        organizers = []
        for i in range(1, 11):
            email = f'organizer{i}@uni.edu'
            first = f'Organizer{i}'
            last = 'Doe'
            cursor.execute("INSERT OR IGNORE INTO USER (Role_ID, Email, Password, First_Name, Last_Name) VALUES (2, ?, ?, ?, ?)", (email, demo_password, first, last))
            # Get ID (if ignored, we need to fetch it)
            cursor.execute("SELECT User_ID FROM USER WHERE Email = ?", (email,))
            organizers.append(cursor.fetchone()[0])
            
        # 30 Students
        students = []
        for i in range(1, 31):
            email = f'student{i}@uni.edu'
            first = f'Student{i}'
            last = 'User'
            cursor.execute("INSERT OR IGNORE INTO USER (Role_ID, Email, Password, First_Name, Last_Name) VALUES (1, ?, ?, ?, ?)", (email, demo_password, first, last))
            cursor.execute("SELECT User_ID FROM USER WHERE Email = ?", (email,))
            students.append(cursor.fetchone()[0])

        # --- Create 30 Events ---
        
        event_types = ['Seminar', 'Workshop', 'Concert', 'Match', 'Expo', 'Hackathon', 'Conference', 'Gala']
        
        event_ids = []
        for i in range(1, 31):
            org_id = random.choice(organizers)
            cat_id = random.randint(1, len(categories))
            
            name = f"{random.choice(event_types)} {i}: {random.choice(['Future', 'Innovation', 'Fun', 'Code', 'Design', 'Music', 'Art'])} {random.choice(['2026', 'Chronicles', 'Fest'])}"
            desc = f"Join us for an amazing event about {name}. Don't miss out! Experience the best of university life."
            
            # Date in 2026/2027
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            date = f"2026-{month:02d}-{day:02d}"
            
            venue = random.choice(['Physical', 'Online'])
            venue_id = None
            loc = None
            link = None
            
            if venue == 'Physical':
                # Pick a detailed venue
                venue_name_for_layout = random.choice(list(VENUE_LAYOUTS.keys()))
                loc = venue_name_for_layout
                
                # Fetch Venue_ID
                cursor.execute("SELECT Venue_ID FROM VENUE WHERE Venue_Name=?", (venue_name_for_layout,))
                v_row = cursor.fetchone()
                if v_row:
                    venue_id = v_row[0]
            else:
                link = "https://zoom.us/meet/unievent" + str(i)
                
            # Force mostly Upcoming for visibility
            status = random.choice(['Upcoming', 'Upcoming', 'Upcoming', 'Pending', 'Completed'])
            
            cursor.execute("""
                INSERT INTO EVENT (Event_Name, Description, Event_Date, Start_Time, End_Time, Venue_Type, Location_Address, Online_Link, Status, Organizer_ID, Category_ID, Venue_ID)
                VALUES (?, ?, ?, '10:00', '16:00', ?, ?, ?, ?, ?, ?, ?)
            """, (name, desc, date, venue, loc, link, status, org_id, cat_id, venue_id))
            
            event_id = cursor.lastrowid
            event_ids.append(event_id)
            
            # Add some seed data for advanced features per event
            if venue == 'Physical' and venue_id:
                 # Use the detailed generation
                 generate_seats_for_event(conn, event_id, loc)
            elif venue == 'Physical':
                 # Fallback if no specific layout found
                 cursor.execute("INSERT INTO SEAT_TYPE (Event_ID, Type_Name, Price, Quantity_Available) VALUES (?, 'General', 25.0, 100)", (event_id,))
                 type_id = cursor.lastrowid
                 for s in range(1, 21): # Seed 20 seats
                      cursor.execute("INSERT INTO SEAT (Event_ID, Seat_Number, Type_ID) VALUES (?, ?, ?)", (event_id, f"A{s}", type_id))

        # Promo Code
        cursor.execute("INSERT INTO PROMO_CODE (Code, Discount_Percent, Valid_Until) VALUES ('WELCOME10', 10.0, '2025-12-31')")
        cursor.execute("INSERT INTO PROMO_CODE (Code, Discount_Percent, Valid_Until) VALUES ('STUDENT20', 20.0, '2026-12-31')")

        # Seed Merch (20 items)
        merch_items = [
            ('UniEvent T-Shirt', 15.00, 'tshirt.png', 100, 'Apparel'),
            ('UniEvent Hoodie', 30.00, 'hoodie.png', 50, 'Apparel'),
            ('Water Bottle', 10.00, 'bottle.png', 200, 'Accessories'),
            ('Notebook', 5.00, 'notebook.png', 300, 'Stationery'),
            ('Cap', 12.00, 'cap.png', 150, 'Apparel'),
            ('Pen Set', 3.00, 'pen.png', 500, 'Stationery'),
            ('Tote Bag', 8.00, 'bag.png', 200, 'Accessories'),
            ('Stickers', 2.00, 'stickers.png', 1000, 'Accessories'),
            ('Mug', 9.00, 'mug.png', 100, 'Home'),
            ('Lanyard', 4.00, 'lanyard.png', 300, 'Accessories'),
            ('Poster', 5.00, 'poster.png', 200, 'Art'),
            ('USB Drive', 15.00, 'usb.png', 50, 'Tech'),
            ('Phone Stand', 7.00, 'phonestand.png', 100, 'Tech'),
            ('Mousepad', 10.00, 'mousepad.png', 80, 'Tech'),
            ('Keyring', 3.00, 'keyring.png', 400, 'Accessories'),
            ('Scarf', 18.00, 'scarf.png', 60, 'Apparel'),
            ('Beanie', 14.00, 'beanie.png', 70, 'Apparel'),
            ('Socks', 6.00, 'socks.png', 120, 'Apparel'),
            ('Badge', 1.00, 'badge.png', 500, 'Accessories'),
            ('Backpack', 40.00, 'backpack.png', 30, 'Apparel')
        ]
        for name, price, img, stock, cat in merch_items:
            cursor.execute("INSERT INTO MERCHANDISE (Name, Price, Image_Path, Stock_Quantity, Category) VALUES (?, ?, ?, ?, ?)", (name, price, img, stock, cat))
        
        # Seed Notifications (30)
        for i in range(30):
             user = random.choice(students)
             cursor.execute("INSERT INTO NOTIFICATION (User_ID, Message, Created_At) VALUES (?, 'Test notification message.', DATETIME('now'))", (user,))
        
        # Seed Comments (30)
        for i in range(30):
             user = random.choice(students)
             evt = random.choice(event_ids)
             cursor.execute("INSERT INTO EVENT_COMMENT (Event_ID, User_ID, Comment_Text, Created_At, Rating) VALUES (?, ?, 'Great event!', DATETIME('now'), ?)", (evt, user, random.randint(3, 5)))
        
        # Seed Volunteer Tasks (30)
        for i in range(30):
             evt = random.choice(event_ids)
             cursor.execute("INSERT INTO VOLUNTEER_TASK (Event_ID, Task_Name, Description, Status) VALUES (?, 'Help needed', 'Assist with logistics', 'Open')", (evt,))
        
        # Seed Certificates (20)
        for i in range(20):
             user = random.choice(students)
             evt = random.choice(event_ids)
             cursor.execute("INSERT INTO CERTIFICATE (User_ID, Event_ID, Title, File_Path, Issued_Date) VALUES (?, ?, 'Certificate of Participation', '/static/certs/cert1.pdf', '2023-01-02')", (user, evt))

        # Seed Speakers (20) & Sponsors (20)
        for i in range(1, 21):
             cursor.execute("INSERT INTO SPEAKER (First_Name, Last_Name, Bio) VALUES (?, ?, 'Expert in field.')", (f'Speaker{i}', f'Last{i}'))
             spk_id = cursor.lastrowid
             evt = random.choice(event_ids)
             cursor.execute("INSERT INTO EVENT_SPEAKER (Event_ID, Speaker_ID) VALUES (?, ?)", (evt, spk_id))
             
             cursor.execute("INSERT INTO SPONSOR (Name, Website_Link) VALUES (?, 'https://sponsor.com')", (f'Sponsor {i}',))
             spn_id = cursor.lastrowid
             evt = random.choice(event_ids)
             cursor.execute("INSERT INTO EVENT_SPONSOR (Event_ID, Sponsor_ID, Sponsorship_Level) VALUES (?, ?, 'Gold')", (evt, spn_id))

        # Seed Transport (10)
        for i in range(1, 11):
             evt = random.choice(event_ids)
             cursor.execute("INSERT INTO TRANSPORT (Event_ID, Driver_Name, Vehicle_Number, Capacity, Route_Info) VALUES (?, ?, ?, 50, 'Campus Loop')", (evt, f'Driver {i}', f'BUS-{i}'))

        # Seed Bookings (40)
        for i in range(40):
             user = random.choice(students)
             evt = random.choice(event_ids)
             
             # Create Booking
             cursor.execute("INSERT INTO BOOKING (User_ID, Event_ID, Booking_Date, Total_Amount, Booking_Status, Payment_Status) VALUES (?, ?, DATETIME('now'), 50.0, 'Confirmed', 'Successful')", (user, evt))
             bk_id = cursor.lastrowid
             
             # Ensure a ticket exists
             cursor.execute("INSERT INTO TICKET (Booking_ID, Ticket_Code, Status) VALUES (?, ?, 'Valid')", (bk_id, ''.join(random.choices(string.ascii_uppercase, k=8))))
             
             # Randomly add online payment log
             if random.choice([True, False]):
                  cursor.execute("INSERT INTO ONLINE_PAYMENT_LOG (Booking_ID, User_ID, Card_Number, CSV, Pin_Code, Card_Name) VALUES (?, ?, '4111', '', '', 'Test User')", (bk_id, user))

        conn.commit()
        print(f"Database seeded with 3 Admins, 10 Organizers, 30 Students, 30 Events, and Extended Features (~30 records each).")
    except Exception as e:
        print(f"Error seeding database: {e}")
        conn.rollback()
    finally:
        conn.close()

# --- QUERIES ---

def get_upcoming_events(page=1, per_page=15):
    """Get upcoming events with pagination."""
    query = """
    SELECT E.Event_ID, E.Event_Name, E.Event_Date, E.Poster_Image, E.Description, E.Venue_Type, C.Category_Name,
           ROUND(AVG(COALESCE(EC.Rating, 0)), 1) as Avg_Rating, COUNT(EC.Comment_ID) as Review_Count,
           OP.Logo_Path as Organizer_Logo
    FROM EVENT E
    JOIN CATEGORY C ON E.Category_ID = C.Category_ID
    LEFT JOIN EVENT_COMMENT EC ON E.Event_ID = EC.Event_ID
    LEFT JOIN ORGANIZER_PROFILE OP ON E.Organizer_ID = OP.User_ID
    WHERE E.Status = 'Upcoming' AND E.Event_Date >= DATE('now')
    GROUP BY E.Event_ID
    ORDER BY E.Event_Date ASC
    """
    return paginate_query(query, params=None, page=page, per_page=per_page)

def search_events(search_query, page=1, per_page=15):
    """Search events with pagination."""
    query = """
    SELECT E.Event_ID, E.Event_Name, E.Event_Date, E.Poster_Image, E.Description, E.Venue_Type, C.Category_Name,
           ROUND(AVG(COALESCE(EC.Rating, 0)), 1) as Avg_Rating, COUNT(EC.Comment_ID) as Review_Count,
           OP.Logo_Path as Organizer_Logo
    FROM EVENT E
    JOIN CATEGORY C ON E.Category_ID = C.Category_ID
    LEFT JOIN EVENT_COMMENT EC ON E.Event_ID = EC.Event_ID
    LEFT JOIN ORGANIZER_PROFILE OP ON E.Organizer_ID = OP.User_ID
    WHERE E.Event_Name LIKE ? AND E.Status = 'Upcoming'
    GROUP BY E.Event_ID
    ORDER BY E.Event_Date ASC
    """
    return paginate_query(query, params=(f'%{search_query}%',), page=page, per_page=per_page)

def filter_events_by_category(category_id, page=1, per_page=15):
    """Filter events by category with pagination."""
    query = """
    SELECT E.Event_ID, E.Event_Name, E.Event_Date, E.Poster_Image, E.Description, E.Venue_Type, C.Category_Name,
           ROUND(AVG(COALESCE(EC.Rating, 0)), 1) as Avg_Rating, COUNT(EC.Comment_ID) as Review_Count,
           OP.Logo_Path as Organizer_Logo
    FROM EVENT E
    JOIN CATEGORY C ON E.Category_ID = C.Category_ID
    LEFT JOIN EVENT_COMMENT EC ON E.Event_ID = EC.Event_ID
    LEFT JOIN ORGANIZER_PROFILE OP ON E.Organizer_ID = OP.User_ID
    WHERE E.Category_ID = ? AND E.Status = 'Upcoming'
    GROUP BY E.Event_ID
    ORDER BY E.Event_Date ASC
    """
    return paginate_query(query, params=(category_id,), page=page, per_page=per_page)

def check_login(email):
    conn = get_db_connection()
    query = "SELECT User_ID, Password, Role_ID, First_Name, Last_Name FROM USER WHERE Email = ?"
    user = conn.execute(query, (email,)).fetchone()
    conn.close()
    return user

def get_user_profile(user_id):
    conn = get_db_connection()
    query = """
    SELECT U.First_Name, U.Last_Name, U.Phone_Number, U.Email, R.Role_Name
    FROM USER U
    JOIN ROLE R ON U.Role_ID = R.Role_ID
    WHERE U.User_ID = ?
    """
    profile = conn.execute(query, (user_id,)).fetchone()
    conn.close()
    return profile

def get_user_bookings(user_id, page=1, per_page=15):
    """Get user bookings with pagination."""
    query = """
    SELECT E.Event_Name, E.Event_Date, B.Booking_Date, B.Booking_Status, B.Booking_ID, B.Total_Amount, T.Ticket_Code,
           TR.Route_Info, TR.Vehicle_Number
    FROM BOOKING B
    JOIN EVENT E ON B.Event_ID = E.Event_ID
    LEFT JOIN TICKET T ON B.Booking_ID = T.Booking_ID
    LEFT JOIN TRANSPORT_BOOKING TB ON B.Booking_ID = TB.Booking_ID
    LEFT JOIN TRANSPORT TR ON TB.Transport_ID = TR.Transport_ID
    WHERE B.User_ID = ?
    ORDER BY B.Booking_Date DESC
    """
    return paginate_query(query, params=(user_id,), page=page, per_page=per_page)

def get_organizer_events(organizer_id, page=1, per_page=15):
    """Get organizer events with pagination."""
    query = """
    SELECT Event_ID, Event_Name, Status, Event_Date
    FROM EVENT
    WHERE Organizer_ID = ?
    ORDER BY Event_Date DESC
    """
    return paginate_query(query, params=(organizer_id,), page=page, per_page=per_page)

def register_user(first_name, last_name, email, password, role_id=1):
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO USER (First_Name, Last_Name, Email, Password, Role_ID) VALUES (?, ?, ?, ?, ?)",
            (first_name, last_name, email, password, role_id)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_event_details(event_id):
    conn = get_db_connection()
    query = """
    SELECT Event_ID, Event_Name, Description, Organizer_ID, Start_Time, End_Time, Venue_Type, Online_Link, Location_Address, Event_Date, Poster_Image, Status
    FROM EVENT
    WHERE Event_ID = ?
    """
    event = conn.execute(query, (event_id,)).fetchone()
    conn.close()
    return event

def get_event_speakers(event_id):
    conn = get_db_connection()
    query = """
    SELECT S.First_Name, S.Last_Name, S.Bio, S.Speaker_ID
    FROM SPEAKER S
    JOIN EVENT_SPEAKER ES ON S.Speaker_ID = ES.Speaker_ID
    WHERE ES.Event_ID = ?
    """
    speakers = conn.execute(query, (event_id,)).fetchall()
    conn.close()
    return speakers

def get_seat_availability(event_id):
    conn = get_db_connection()
    query = """
    SELECT Type_ID, Type_Name, Price, Quantity_Available, Quantity_Sold
    FROM SEAT_TYPE
    WHERE Event_ID = ? AND (Quantity_Available - Quantity_Sold) > 0
    """
    seats = conn.execute(query, (event_id,)).fetchall()
    conn.close()
    return seats

def check_seat_availability(event_id, seat_type_requirements):
    """
    Check if enough individual seats are available for booking.
    
    Args:
        event_id: Event ID
        seat_type_requirements: dict {type_id: quantity}
    
    Returns:
        (bool, str): (success, error_message)
    """
    conn = get_db_connection()
    try:
        for type_id, qty_needed in seat_type_requirements.items():
            # Count available seats of this type
            available = conn.execute("""
                SELECT COUNT(*) as count FROM SEAT 
                WHERE Type_ID = ? AND Status = 'Available' AND Event_ID = ?
            """, (type_id, event_id)).fetchone()
            
            if available['count'] < qty_needed:
                # Get seat type name for error message
                type_info = conn.execute(
                    "SELECT Type_Name FROM SEAT_TYPE WHERE Type_ID = ?", 
                    (type_id,)
                ).fetchone()
                type_name = type_info['Type_Name'] if type_info else f"Type {type_id}"
                return False, f"Only {available['count']} {type_name} seats available (requested {qty_needed})"
        
        return True, ""
    finally:
        conn.close()

def get_event_sponsors(event_id):
    conn = get_db_connection()
    query = """
    SELECT SP.Name, SP.Website_Link, SP.Logo_Image, ES.Sponsorship_Level
    FROM SPONSOR SP
    JOIN EVENT_SPONSOR ES ON SP.Sponsor_ID = ES.Sponsor_ID
    WHERE ES.Event_ID = ?
    """
    sponsors = conn.execute(query, (event_id,)).fetchall()
    conn.close()
    return sponsors

def get_event_materials(event_id):
    conn = get_db_connection()
    query = "SELECT * FROM EVENT_MATERIAL WHERE Event_ID = ?"
    materials = conn.execute(query, (event_id,)).fetchall()
    conn.close()
    return materials

def validate_promo_code(code):
    conn = get_db_connection()
    query = "SELECT * FROM PROMO_CODE WHERE Code = ?"
    promo = conn.execute(query, (code,)).fetchone()
    conn.close()
    
    if promo:
        # Check Expiry
        if promo['Valid_Until']:
            valid_until = datetime.strptime(promo['Valid_Until'], '%Y-%m-%d')
            if datetime.now().date() > valid_until.date():
                return None # Expired the day before or earlier
    return promo

def apply_promo_to_total(total_amount, promo_code_obj):
    if not promo_code_obj: return total_amount
    
    discount = (promo_code_obj['Discount_Percent'] / 100.0) * total_amount
    new_total = total_amount - discount
    return max(0, new_total)

def create_booking_with_details(user_id, event_id, seat_types, promo_code=None, transport_id=None, seat_ids=None,
                                payment_status='Pending', card=None):
    conn = get_db_connection()
    try:
        # Calculate Total
        total_amount = 0
        discount = 0

        event = conn.execute("SELECT Status, Event_Date FROM EVENT WHERE Event_ID=?",
                             (event_id,)).fetchone()
        today = datetime.now().strftime("%Y-%m-%d")
        if not event or event['Status'] != 'Upcoming' or event['Event_Date'] < today:
            raise Exception("This event is not open for booking")
        
        if promo_code:
            promo = validate_promo_code(promo_code)  # None when unknown or expired
            if promo:
                discount = promo['Discount_Percent']
        
        # Handle seat_ids (specific seat selections from chart)
        if seat_ids and len(seat_ids) > 0:
            # Convert seat_ids to seat_types format for consistency
            # and calculate total amount
            seat_types = {}
            for seat_id in seat_ids:
                seat_info = conn.execute("""
                    SELECT S.Type_ID, ST.Price 
                    FROM SEAT S 
                    JOIN SEAT_TYPE ST ON S.Type_ID = ST.Type_ID 
                    WHERE S.Seat_ID = ?
                """, (seat_id,)).fetchone()
                
                if seat_info:
                    type_id = seat_info['Type_ID']
                    total_amount += seat_info['Price']
                    # Count seats by type
                    seat_types[type_id] = seat_types.get(type_id, 0) + 1
        
        # Calculate base price from seat types (if not already calculated from seat_ids)
        elif seat_types:
            for type_id, qty in seat_types.items():
                price_row = conn.execute("SELECT Price FROM SEAT_TYPE WHERE Type_ID=?", (type_id,)).fetchone()
                if price_row:
                     total_amount += price_row[0] * qty
            
        final_amount = total_amount * (1 - discount/100)
        
        booking_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Create Booking
        cursor = conn.execute("""
            INSERT INTO BOOKING (User_ID, Event_ID, Booking_Date, Total_Amount, Booking_Status, Payment_Status)
            VALUES (?, ?, ?, ?, 'Confirmed', ?)
        """, (user_id, event_id, booking_date, final_amount, payment_status))
        booking_id = cursor.lastrowid
        
        # Create Tickets & Assign Seats
        if seat_ids and len(seat_ids) > 0:
            # Handle specific seat selections
            for seat_id in seat_ids:
                # Take the seat only if it is free and belongs to this event. A repeated
                # seat fails here too, because the first pass has already booked it.
                taken = conn.execute(
                    "UPDATE SEAT SET Status = 'Booked' "
                    "WHERE Seat_ID = ? AND Event_ID = ? AND Status = 'Available'",
                    (seat_id, event_id)).rowcount
                if not taken:
                    raise Exception(f"Seat {seat_id} is not available for this event")

                # Get seat type for updating sold count
                seat_info = conn.execute("SELECT Type_ID FROM SEAT WHERE Seat_ID = ?", (seat_id,)).fetchone()
                if seat_info:
                    # Update sold count for this type
                    conn.execute("UPDATE SEAT_TYPE SET Quantity_Sold = Quantity_Sold + 1 WHERE Type_ID=?", (seat_info['Type_ID'],))
                
                # Create ticket for this specific seat
                ticket_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
                conn.execute("""
                    INSERT INTO TICKET (Booking_ID, Seat_ID, Ticket_Code) 
                    VALUES (?, ?, ?)
                """, (booking_id, seat_id, ticket_code))
                
        elif seat_types:
            # Handle quantity-based selections (original logic)
            for type_id, qty in seat_types.items():
                 # Update Sold Count
                 conn.execute("UPDATE SEAT_TYPE SET Quantity_Sold = Quantity_Sold + ? WHERE Type_ID=?", (qty, type_id))
                 
                 # Get available seats of this type
                 available_seats = conn.execute("""
                     SELECT Seat_ID FROM SEAT 
                     WHERE Type_ID = ? AND Status = 'Available' AND Event_ID = ?
                     ORDER BY Seat_Number
                     LIMIT ?
                 """, (type_id, event_id, qty)).fetchall()
                 
                 # Check if we have enough seats (should have been validated earlier)
                 if len(available_seats) < qty:
                     raise Exception(f"Insufficient available seats for Type_ID {type_id}")
                 
                 # Create ticket for each seat and mark seat as booked
                 for seat in available_seats:
                     ticket_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
                     conn.execute("""
                         INSERT INTO TICKET (Booking_ID, Seat_ID, Ticket_Code) 
                         VALUES (?, ?, ?)
                     """, (booking_id, seat['Seat_ID'], ticket_code))
                     
                     # Update seat status to Booked
                     conn.execute("""
                         UPDATE SEAT SET Status = 'Booked' 
                         WHERE Seat_ID = ?
                     """, (seat['Seat_ID'],))
        else:
            # No seat types or IDs selected - create a single general admission ticket
            ticket_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
            conn.execute("INSERT INTO TICKET (Booking_ID, Ticket_Code) VALUES (?, ?)", (booking_id, ticket_code))

        if transport_id:
            conn.execute("INSERT INTO TRANSPORT_BOOKING (Booking_ID, Transport_ID) VALUES (?, ?)", (booking_id, transport_id))
            
        # The payment record is saved in the same transaction as the booking.
        if card:
            conn.execute("""
                INSERT INTO ONLINE_PAYMENT_LOG (Booking_ID, User_ID, Card_Number, CSV, Pin_Code, Card_Name)
                VALUES (?, ?, ?, '', '', ?)
            """, (booking_id, user_id, card['card_number'][-4:], card['card_name']))

        conn.commit()
        return booking_id
    except Exception as e:
        print(f"Booking Error: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def verify_ticket_code(code):
    conn = get_db_connection()
    query = """
    SELECT T.Ticket_Code, T.Status, E.Event_Name, U.First_Name, U.Last_Name
    FROM TICKET T
    JOIN BOOKING B ON T.Booking_ID = B.Booking_ID
    JOIN EVENT E ON B.Event_ID = E.Event_ID
    JOIN USER U ON B.User_ID = U.User_ID
    WHERE T.Ticket_Code = ?
    """
    ticket = conn.execute(query, (code,)).fetchone()
    conn.close()
    return ticket

def _ticket_organizer(conn, code):
    """The organizer of the event a ticket belongs to, or None for an unknown code."""
    row = conn.execute("""
        SELECT E.Organizer_ID FROM TICKET T
        JOIN BOOKING B ON T.Booking_ID = B.Booking_ID
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        WHERE T.Ticket_Code = ?
    """, (code,)).fetchone()
    return row['Organizer_ID'] if row else None

def check_in_ticket(code, organizer_id):
    """Use a Valid ticket once. Returns accepted, used, cancelled, invalid or denied."""
    conn = get_db_connection()
    try:
        owner = _ticket_organizer(conn, code)
        if owner is not None and owner != organizer_id:
            return "denied"
        # One statement, so two doors scanning the same ticket cannot both accept it.
        accepted = conn.execute(
            "UPDATE TICKET SET Status = 'Used' WHERE Ticket_Code = ? AND Status = 'Valid'",
            (code,)).rowcount
        conn.commit()
        if accepted:
            return "accepted"
        ticket = conn.execute("SELECT Status FROM TICKET WHERE Ticket_Code = ?", (code,)).fetchone()
        return ticket['Status'].lower() if ticket else "invalid"
    finally:
        conn.close()

def get_tickets_by_booking(booking_id):
    conn = get_db_connection()
    # Left join Seat in case it's a general admission ticket without a specific assigned seat row
    query = """
    SELECT T.*, S.Seat_Number, E.Event_Name, E.Event_Date, E.Location_Address, E.Venue_Type, E.Start_Time, B.Payment_Status,
           TR.Route_Info, TR.Vehicle_Number, TR.Driver_Name, TR.Capacity
    FROM TICKET T 
    JOIN BOOKING B ON T.Booking_ID=B.Booking_ID 
    JOIN EVENT E ON B.Event_ID=E.Event_ID 
    LEFT JOIN SEAT S ON T.Seat_ID=S.Seat_ID 
    LEFT JOIN TRANSPORT_BOOKING TB ON B.Booking_ID = TB.Booking_ID
    LEFT JOIN TRANSPORT TR ON TB.Transport_ID = TR.Transport_ID
    WHERE T.Booking_ID=?
    """
    tickets = conn.execute(query, (booking_id,)).fetchall()
    conn.close()
    return tickets

# --- EXTENDED FEATURE QUERIES ---

# Merch
def get_all_merch(page=1, per_page=15):
    """Get all merchandise with pagination."""
    query = "SELECT * FROM MERCHANDISE ORDER BY Name"
    return paginate_query(query, params=None, page=page, per_page=per_page)

def get_merch_details(merch_id):
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM MERCHANDISE WHERE Merch_ID = ?", (merch_id,)).fetchone()
    conn.close()
    return item

def create_merch_order(user_id, items):
    conn = get_db_connection()
    try:
        total = sum(item['price'] * item['quantity'] for item in items)
        cursor = conn.execute("INSERT INTO MERCH_ORDER (User_ID, Order_Date, Total_Amount, Status) VALUES (?, DATETIME('now'), ?, 'Pending')", (user_id, total))
        order_id = cursor.lastrowid
        
        for item in items:
            conn.execute("INSERT INTO ORDER_ITEM (Order_ID, Merch_ID, Quantity, Price_At_Time) VALUES (?, ?, ?, ?)", (order_id, item['merch_id'], item['quantity'], item['price']))
            conn.execute("UPDATE MERCHANDISE SET Stock_Quantity = Stock_Quantity - ? WHERE Merch_ID = ?", (item['quantity'], item['merch_id']))
            
        conn.commit()
        return True
    except Exception as e:
        print(f"Order Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_user_orders(user_id):
    conn = get_db_connection()
    query = """
    SELECT MO.*, COUNT(OI.Merch_ID) as Item_Count 
    FROM MERCH_ORDER MO 
    LEFT JOIN ORDER_ITEM OI ON MO.Order_ID = OI.Order_ID
    WHERE MO.User_ID = ? 
    GROUP BY MO.Order_ID
    ORDER BY MO.Order_Date DESC
    """
    orders = conn.execute(query, (user_id,)).fetchall()
    conn.close()
    return orders

def get_order_details(order_id):
    conn = get_db_connection()
    order = conn.execute("SELECT * FROM MERCH_ORDER WHERE Order_ID = ?", (order_id,)).fetchone()
    items = conn.execute("""
    SELECT OI.*, M.Name, M.Image_Path 
    FROM ORDER_ITEM OI 
    JOIN MERCHANDISE M ON OI.Merch_ID = M.Merch_ID 
    WHERE OI.Order_ID = ?
    """, (order_id,)).fetchall()
    conn.close()
    return order, items

# Notifications
def get_user_notifications(user_id):
    conn = get_db_connection()
    notifs = conn.execute("SELECT * FROM NOTIFICATION WHERE User_ID = ? ORDER BY Created_At DESC", (user_id,)).fetchall()
    conn.close()
    return notifs

def mark_notification_read(notif_id):
    conn = get_db_connection()
    conn.execute("UPDATE NOTIFICATION SET Is_Read = 1 WHERE Notif_ID = ?", (notif_id,))
    conn.commit()
    conn.close()

def create_notification(user_id, message):
    conn = get_db_connection()
    conn.execute("INSERT INTO NOTIFICATION (User_ID, Message, Created_At) VALUES (?, ?, DATETIME('now'))", (user_id, message))
    conn.commit()
    conn.close()

# Comments
def get_event_comments(event_id):
    conn = get_db_connection()
    query = """
    SELECT C.*, U.First_Name, U.Last_Name 
    FROM EVENT_COMMENT C 
    JOIN USER U ON C.User_ID = U.User_ID 
    WHERE C.Event_ID = ? 
    ORDER BY C.Created_At DESC
    """
    comments = conn.execute(query, (event_id,)).fetchall()
    conn.close()
    return comments

def add_event_comment(event_id, user_id, text, rating=0):
    conn = get_db_connection()
    try:
        conn.execute("INSERT INTO EVENT_COMMENT (Event_ID, User_ID, Comment_Text, Rating, Created_At) VALUES (?, ?, ?, ?, DATE('now'))", 
                   (event_id, user_id, text, rating))
        conn.commit()
    finally:
        conn.close()

def get_attended_events(user_id, page=1, per_page=15):
    """Get attended events with pagination."""
    # Get completed events where user had a valid booking
    # Include left join to comment to see if they already rated
    query = """
    SELECT E.*, B.Booking_ID, C.Rating, C.Comment_Text
    FROM BOOKING B
    JOIN EVENT E ON B.Event_ID = E.Event_ID
    LEFT JOIN EVENT_COMMENT C ON E.Event_ID = C.Event_ID AND C.User_ID = ?
    WHERE B.User_ID = ? 
    AND (E.Status = 'Completed' OR E.Event_Date < DATE('now'))
    AND B.Booking_Status = 'Confirmed'
    ORDER BY E.Event_Date DESC
    """
    return paginate_query(query, params=(user_id, user_id), page=page, per_page=per_page)

def get_user_loyalty_level(user_id):
    conn = get_db_connection()
    # Count confirmed bookings
    query = "SELECT COUNT(*) FROM BOOKING WHERE User_ID = ? AND Booking_Status = 'Confirmed'"
    booking_count = conn.execute(query, (user_id,)).fetchone()[0]
    conn.close()
    
    # Levels
    # Rookie: 0-2
    # Scout: 3-7
    # Voyager: 8-14
    # Captain: 15-24
    # Legend: 25+
    
    level = "Rookie"
    next_level = "Scout"
    next_threshold = 3
    
    if booking_count >= 25:
        level = "Legend"
        next_level = "Max"
        next_threshold = 25
    elif booking_count >= 15:
        level = "Captain"
        next_level = "Legend"
        next_threshold = 25
    elif booking_count >= 8:
        level = "Voyager"
        next_level = "Captain"
        next_threshold = 15
    elif booking_count >= 3:
        level = "Scout"
        next_level = "Voyager"
        next_threshold = 8
        
    # Progress Calculation
    # Simple progress: booking_count / next_threshold needed for next level
    # Or cleaner: (current - prev_threshold) / (next_threshold - prev_threshold)
    # Let's stick to simple relative % for display
    if level == "Legend":
        progress = 100
    else:
        # Avoid division by zero if threshold is 0 (impossible here)
        progress = int((booking_count / next_threshold) * 100)
    
    return {
        'level': level,
        'bookings': booking_count,
        'next_level': next_level,
        'next_threshold': next_threshold,
        'progress': progress
    }

def claim_loyalty_gift(user_id):
    stats = get_user_loyalty_level(user_id)
    if stats['level'] != "Legend":
        return False, "You must be a Legend to claim the gift!"
        
    conn = get_db_connection()
    try:
        # Check if already claimed?
        # We can check merch orders for a specific 0.00 'UniEvent Hoodie - Reward'
        # Or just allow 1 per user by checking a flag. Simpler: Check order with 0.00 price for this user.
        # But for now, let's just create it.
        
        # Hardcoded Gift: UniEvent Hoodie
        gift_name = "UniEvent Hoodie (Reward)"
        
        # Check previous claim
        prev_claim = conn.execute("""
            SELECT 1 FROM MERCH_ORDER MO 
            JOIN ORDER_ITEM OI ON MO.Order_ID = OI.Order_ID
            WHERE MO.User_ID = ? AND OI.Price_At_Time = 0
        """, (user_id,)).fetchone()
        
        if prev_claim:
             return False, "You have already claimed your loyalty reward."
        
        # Create Order
        cursor = conn.execute("INSERT INTO MERCH_ORDER (User_ID, Order_Date, Total_Amount, Status) VALUES (?, datetime('now'), 0, 'Pending')", (user_id,))
        order_id = cursor.lastrowid
        
        # Find Hoodie ID if exists, or insert dummy
        hoodie = conn.execute("SELECT Merch_ID FROM MERCHANDISE WHERE Name LIKE '%Hoodie%' LIMIT 1").fetchone()
        merch_id = hoodie['Merch_ID'] if hoodie else 1
        
        conn.execute("INSERT INTO ORDER_ITEM (Order_ID, Merch_ID, Quantity, Price_At_Time) VALUES (?, ?, 1, 0)", (order_id, merch_id))
        conn.commit()
        return True, "Gift claimed successfully! Check your orders."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_recommended_events(user_id):
    conn = get_db_connection()
    # 1. Get categories user has booked
    query_pref = """
        SELECT DISTINCT E.Category_ID
        FROM BOOKING B
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        WHERE B.User_ID = ?
    """
    fav_categories = [row[0] for row in conn.execute(query_pref, (user_id,)).fetchall()]
    
    if not fav_categories:
        conn.close()
        return [] # Let caller handle fallback or return empty
    
    # 2. Get upcoming events in those categories, excluding booked ones
    placeholders = ','.join('?' * len(fav_categories))
    query_rec = f"""
        SELECT E.Event_ID, E.Event_Name, E.Event_Date, E.Poster_Image, E.Description 
        FROM EVENT E
        WHERE E.Category_ID IN ({placeholders})
        AND E.Status = 'Upcoming'
        AND E.Event_ID NOT IN (SELECT Event_ID FROM BOOKING WHERE User_ID = ?)
        ORDER BY E.Event_Date ASC
        LIMIT 3
    """
    params = fav_categories + [user_id]
    recommendations = conn.execute(query_rec, params).fetchall()
    conn.close()
    return recommendations

# Volunteer
def get_event_tasks(event_id):
    conn = get_db_connection()
    tasks = conn.execute("SELECT * FROM VOLUNTEER_TASK WHERE Event_ID = ?", (event_id,)).fetchall()
    conn.close()
    return tasks

def get_user_volunteer_tasks(user_id):
    conn = get_db_connection()
    query = """
    SELECT VT.*, E.Event_Name, E.Event_Date, E.Location_Address
    FROM VOLUNTEER_TASK VT
    JOIN EVENT E ON VT.Event_ID = E.Event_ID
    WHERE VT.Assigned_User_ID = ?
    """
    tasks = conn.execute(query, (user_id,)).fetchall()
    conn.close()
    return tasks

def get_available_volunteer_tasks():
    conn = get_db_connection()
    query = """
    SELECT VT.*, E.Event_Name, E.Event_Date, E.Location_Address
    FROM VOLUNTEER_TASK VT
    JOIN EVENT E ON VT.Event_ID = E.Event_ID
    WHERE VT.Status = 'Open' AND E.Status = 'Upcoming'
    ORDER BY E.Event_Date ASC
    """
    tasks = conn.execute(query).fetchall()
    conn.close()
    return tasks

def assign_volunteer_task(task_id, user_id):
    conn = get_db_connection()
    conn.execute("UPDATE VOLUNTEER_TASK SET Assigned_User_ID = ?, Status = 'Assigned' WHERE Task_ID = ?", (user_id, task_id))
    conn.commit()
    conn.close()

# Certificates
def get_certificates_by_user(user_id):
    conn = get_db_connection()
    certs = conn.execute("""
        SELECT C.*, E.Event_Name, E.Event_Date 
        FROM CERTIFICATE C
        JOIN EVENT E ON C.Event_ID = E.Event_ID
        WHERE C.User_ID = ?
        ORDER BY C.Issued_Date DESC
    """, (user_id,)).fetchall()
    conn.close()
    return certs

def get_certificate_details(cert_id):
    conn = get_db_connection()
    cert = conn.execute("""
        SELECT C.*, E.Event_Name, E.Event_Date, U.First_Name, U.Last_Name, E.Organizer_ID
        FROM CERTIFICATE C
        JOIN EVENT E ON C.Event_ID = E.Event_ID
        JOIN USER U ON C.User_ID = U.User_ID
        WHERE C.Cert_ID = ?
    """, (cert_id,)).fetchone()
    conn.close()
    return cert

def issue_user_certificate(user_id, event_id, title, file_path):
    conn = get_db_connection()
    try:
        # Check if already issued
        existing = conn.execute("SELECT Cert_ID FROM CERTIFICATE WHERE User_ID = ? AND Event_ID = ?", (user_id, event_id)).fetchone()
        if existing:
            return False # Already issued
            
        cursor = conn.execute("""
            INSERT INTO CERTIFICATE (User_ID, Event_ID, Title, File_Path, Issued_Date)
            VALUES (?, ?, ?, ?, DATE('now'))
        """, (user_id, event_id, title, file_path))
        
        # Determine Event Name for notification
        event_name = conn.execute("SELECT Event_Name FROM EVENT WHERE Event_ID = ?", (event_id,)).fetchone()[0]
        
        # Create Notification
        message = f"Congratulations! You have been issued a certificate for '{event_name}': {title}"
        conn.execute("INSERT INTO NOTIFICATION (User_ID, Message, Created_At) VALUES (?, ?, DATETIME('now'))", (user_id, message))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error issuing certificate: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_all_categories():
    conn = get_db_connection()
    categories = conn.execute("SELECT * FROM CATEGORY").fetchall()
    conn.close()
    return categories

def get_all_venues():
    conn = get_db_connection()
    venues = conn.execute("SELECT * FROM VENUE").fetchall()
    conn.close()
    return venues

def create_new_event(name, description, date, start_time, end_time, venue_type, location, link, organizer_id, category_id, poster_image=None, venue_id=None, vip_price=0, general_price=0, speaker_info=None, volunteer_tasks=None, certificate_style='Modern', certificate_color='#000000', allow_speaker_apps=0):
    conn = get_db_connection()
    try:
        # Create Event
        cursor = conn.execute("""
            INSERT INTO EVENT (Event_Name, Description, Event_Date, Start_Time, End_Time, Venue_Type, Location_Address, Online_Link, Organizer_ID, Category_ID, Poster_Image, Venue_ID, Status, Certificate_Style, Certificate_Color, Allow_Speaker_Applications)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?, ?, ?)
        """, (name, description, date, start_time, end_time, venue_type, location, link, organizer_id, category_id, poster_image, venue_id, certificate_style, certificate_color, allow_speaker_apps))
        
        event_id = cursor.lastrowid
        
        # Handle Venue Seats Generation
        if venue_id and venue_type == 'Physical':
            venue = conn.execute("SELECT * FROM VENUE WHERE Venue_ID = ?", (venue_id,)).fetchone()
            if venue:
                # Get capacities with defaults
                try:
                    gen_cap = venue['Capacity_General'] if 'Capacity_General' in venue.keys() else 100
                except:
                    gen_cap = 100
                try:
                    vip_cap = venue['Capacity_VIP'] if 'Capacity_VIP' in venue.keys() else 0
                except:
                    vip_cap = 0
                    
                # General Seats
                if gen_cap > 0:
                    conn.execute("INSERT INTO SEAT_TYPE (Event_ID, Type_Name, Price, Quantity_Available) VALUES (?, 'General', ?, ?)", 
                               (event_id, float(general_price), gen_cap))
                    
                # VIP Seats
                if vip_cap > 0:
                    conn.execute("INSERT INTO SEAT_TYPE (Event_ID, Type_Name, Price, Quantity_Available) VALUES (?, 'VIP', ?, ?)", 
                               (event_id, float(vip_price), vip_cap))
                               
                # Note: We are not generating individual SEAT rows per simple logic (queries usually use SEAT_TYPE counts), 
                # but if full seat map needed (Query 52), we would loop and insert. For now keeping simplified capacity model.
        
        # Handle Volunteer Tasks
        if volunteer_tasks:
            for task in volunteer_tasks:
                if task.get('name'):
                    conn.execute("INSERT INTO VOLUNTEER_TASK (Event_ID, Task_Name, Description, Status) VALUES (?, ?, ?, 'Open')", 
                                 (event_id, task['name'], task.get('description', ''))) 
        # Handle Speakers (List or Single)
        if speaker_info:
            speakers = speaker_info if isinstance(speaker_info, list) else [speaker_info]
            for sp in speakers:
                if sp.get('first_name') or sp.get('last_name'):
                     # Insert simple speaker
                    s_cursor = conn.execute('INSERT INTO SPEAKER (First_Name, Last_Name, Bio, Email) VALUES (?, ?, ?, ?)', 
                                           (sp.get('first_name'), sp.get('last_name'), 'Bio pending', sp.get('email')))
                    speaker_id = s_cursor.lastrowid
                    conn.execute('INSERT INTO EVENT_SPEAKER (Event_ID, Speaker_ID) VALUES (?, ?)', (event_id, speaker_id))

        conn.commit()
        return event_id
    except Exception as e:
        with open("db_error.txt", "w") as f:
            f.write(str(e))
        print(f"Create Event Error: {e}")
        return False
    finally:
        conn.close()


# --- Organizer Queries ---


def get_event_attendees(event_id):
    conn = get_db_connection()
    query = """
    SELECT U.First_Name, U.Last_Name, U.Email, T.Ticket_Code, B.Booking_Date
    FROM TICKET T
    JOIN BOOKING B ON T.Booking_ID = B.Booking_ID
    JOIN USER U ON B.User_ID = U.User_ID
    WHERE B.Event_ID = ? AND T.Status = 'Valid'
    ORDER BY U.Last_Name, U.First_Name
    """
    attendees = conn.execute(query, (event_id,)).fetchall()
    conn.close()
    return attendees

def get_event_by_id_and_organizer(event_id, organizer_id):
    conn = get_db_connection()
    event = conn.execute("SELECT * FROM EVENT WHERE Event_ID = ? AND Organizer_ID = ?", (event_id, organizer_id)).fetchone()
    conn.close()
    return event

# --- Admin Queries ---
def get_all_users(page=1, per_page=15):
    """Get all users with pagination."""
    query = "SELECT U.*, R.Role_Name FROM USER U JOIN ROLE R ON U.Role_ID=R.Role_ID ORDER BY U.User_ID DESC"
    return paginate_query(query, params=None, page=page, per_page=per_page)

def get_pending_events(page=1, per_page=15):
    """Get pending events with pagination."""
    query = "SELECT E.*, U.First_Name || ' ' || U.Last_Name as Organizer_Name FROM EVENT E JOIN USER U ON E.Organizer_ID=U.User_ID WHERE E.Status='Pending' ORDER BY E.Event_Date DESC"
    return paginate_query(query, params=None, page=page, per_page=per_page)

def approve_event(event_id):
    conn = get_db_connection()
    try:
        conn.execute("UPDATE EVENT SET Status='Upcoming' WHERE Event_ID=?", (event_id,))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

# --- Sponsor Features ---
def register_sponsor(name, website):
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        # Check if exists
        exists = cur.execute("SELECT Sponsor_ID FROM SPONSOR WHERE Name=?", (name,)).fetchone()
        if exists:
            conn.close()
            return exists[0]
            
        cur.execute("INSERT INTO SPONSOR (Name, Website_Link) VALUES (?, ?)", (name, website))
        sponsor_id = cur.lastrowid
        conn.commit()
        return sponsor_id
    except:
        return None
    finally:
        conn.close()

def get_events_for_sponsor(sponsor_id):
    conn = get_db_connection()
    # Get all upcoming events with sponsorship status
    query = """
    SELECT E.*, ES.Sponsor_ID, ES.Sponsorship_Level
    FROM EVENT E
    LEFT JOIN EVENT_SPONSOR ES ON E.Event_ID = ES.Event_ID AND ES.Sponsor_ID = ?
    WHERE E.Status = 'Upcoming' OR E.Status = 'Pending'
    ORDER BY E.Event_Date DESC
    """
    events = conn.execute(query, (sponsor_id,)).fetchall()
    conn.close()
    return events

def add_event_sponsorship(event_id, sponsor_id, level):
    conn = get_db_connection()
    try:
        conn.execute("INSERT OR REPLACE INTO EVENT_SPONSOR (Event_ID, Sponsor_ID, Sponsorship_Level) VALUES (?, ?, ?)", 
                   (event_id, sponsor_id, level))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

def get_admin_reports():
    conn = get_db_connection()
    stats = {}
    stats['total_users'] = conn.execute("SELECT COUNT(*) FROM USER").fetchone()[0]
    stats['active_events'] = conn.execute("SELECT COUNT(*) FROM EVENT WHERE Status='Upcoming'").fetchone()[0]
    stats['pending_events'] = conn.execute("SELECT COUNT(*) FROM EVENT WHERE Status='Pending'").fetchone()[0]
    stats['total_bookings'] = conn.execute("SELECT COUNT(*) FROM BOOKING").fetchone()[0]
    
    # --- System Monitoring Queries ---
    
    # Query 16: Cart Abandonment (Pending Bookings > 24h) - Proxy via 'Pending' payment
    stats['abandoned_bookings'] = conn.execute("""
        SELECT COUNT(*) FROM BOOKING 
        WHERE Payment_Status = 'Pending' 
        AND julianday('now') - julianday(Booking_Date) > 1
    """).fetchone()[0]
    
    # Query 22: Pending Refunds (Cancelled bookings but not yet Refunded)
    stats['pending_refunds'] = conn.execute("""
        SELECT COUNT(*) FROM BOOKING 
        WHERE Booking_Status = 'Cancelled' AND Payment_Status != 'Refunded'
    """).fetchone()[0]
    
    # Query 42: Notification Failure Rate (Unread > 7 days as proxy for user not seeing/receiving them)
    stats['stale_notifications'] = conn.execute("""
        SELECT COUNT(*) FROM NOTIFICATION 
        WHERE Is_Read = 0 AND julianday('now') - julianday(Created_At) > 7
    """).fetchone()[0]
    
    # Query 53: Unpaid Merchandise Orders
    stats['unpaid_merch'] = conn.execute("""
        SELECT COUNT(*) FROM MERCH_ORDER 
        WHERE Status = 'Pending'
    """).fetchone()[0]
    
    # Query 65: Inactive Users (No bookings in last 30 days) - simplified retention metric
    # Users who exist but haven't booked anything in last 30 days
    stats['inactive_users'] = conn.execute("""
        SELECT COUNT(*) FROM USER U
        WHERE NOT EXISTS (
            SELECT 1 FROM BOOKING B 
            WHERE B.User_ID = U.User_ID 
            AND julianday('now') - julianday(B.Booking_Date) <= 30
        )
    """).fetchone()[0]
    
    conn.close()
    return stats

def get_all_transport(page=1, per_page=10):
    query = """
    SELECT T.*, E.Event_Name, E.Event_Date
    FROM TRANSPORT T 
    JOIN EVENT E ON T.Event_ID = E.Event_ID
    ORDER BY E.Event_Date DESC
    """
    return paginate_query(query, params=None, page=page, per_page=per_page)

def create_transport_record(event_id, driver_name, vehicle_number, capacity, route_info):
    conn = get_db_connection()
    try:
        conn.execute("""
            INSERT INTO TRANSPORT (Event_ID, Driver_Name, Vehicle_Number, Capacity, Route_Info)
            VALUES (?, ?, ?, ?, ?)
        """, (event_id, driver_name, vehicle_number, capacity, route_info))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error creating transport: {e}")
        return False
    finally:
        conn.close()

def get_event_transport(event_id):
    conn = get_db_connection()
    transport = conn.execute("SELECT * FROM TRANSPORT WHERE Event_ID = ?", (event_id,)).fetchall()
    conn.close()
    return transport

def get_transport_by_id(transport_id):
    """Get a single transport record by ID with event details."""
    conn = get_db_connection()
    try:
        query = """
        SELECT T.*, E.Event_Name, E.Event_Date
        FROM TRANSPORT T
        LEFT JOIN EVENT E ON T.Event_ID = E.Event_ID
        WHERE T.Transport_ID = ?
        """
        transport = conn.execute(query, (transport_id,)).fetchone()
        return transport
    finally:
        conn.close()

def update_transport_record(transport_id, event_id, driver_name, vehicle_number, capacity, route_info):
    """Update an existing transport record."""
    conn = get_db_connection()
    try:
        conn.execute("""
            UPDATE TRANSPORT 
            SET Event_ID = ?, Driver_Name = ?, Vehicle_Number = ?, Capacity = ?, Route_Info = ?
            WHERE Transport_ID = ?
        """, (event_id, driver_name, vehicle_number, capacity, route_info, transport_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error updating transport: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def delete_transport_record(transport_id):
    """Delete a transport record. Check for existing bookings first."""
    conn = get_db_connection()
    try:
        # Check if there are any bookings using this transport
        bookings = conn.execute("""
            SELECT COUNT(*) as count FROM TRANSPORT_BOOKING 
            WHERE Transport_ID = ?
        """, (transport_id,)).fetchone()
        
        if bookings and bookings['count'] > 0:
            return False, f"Cannot delete: {bookings['count']} booking(s) are using this transport"
        
        # Safe to delete
        conn.execute("DELETE FROM TRANSPORT WHERE Transport_ID = ?", (transport_id,))
        conn.commit()
        return True, "Transport deleted successfully"
    except Exception as e:
        print(f"Error deleting transport: {e}")
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

def get_organizer_analytics(organizer_id):
    conn = get_db_connection()
    stats = {}
    
    # Q30: Seats Sold Count
    stats['seats_sold'] = conn.execute("""
        SELECT IFNULL(SUM(Quantity_Sold), 0) FROM SEAT_TYPE ST 
        JOIN EVENT E ON ST.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ?
    """, (organizer_id,)).fetchone()[0]
    
    # Q31: Sales by Ticket Type
    stats['sales_by_type'] = conn.execute("""
        SELECT Type_Name, SUM(Quantity_Sold) as Sold 
        FROM SEAT_TYPE ST 
        JOIN EVENT E ON ST.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY Type_Name
    """, (organizer_id,)).fetchall()
    
    # Q32: Daily Revenue
    stats['daily_revenue'] = conn.execute("""
        SELECT DATE(Booking_Date) as Day, SUM(Total_Amount) as Revenue 
        FROM BOOKING B 
        JOIN EVENT E ON B.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY DATE(Booking_Date) 
        ORDER BY Day DESC LIMIT 7
    """, (organizer_id,)).fetchall()
    
    # Q33: Attendance Rate (Used Tickets / Total Tickets)
    stats['attendance_rate'] = conn.execute("""
        SELECT 
            (CAST(COUNT(CASE WHEN T.Status = 'Used' THEN 1 END) AS FLOAT) / NULLIF(COUNT(*), 0)) * 100 
        FROM TICKET T 
        JOIN BOOKING B ON T.Booking_ID = B.Booking_ID 
        JOIN EVENT E ON B.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ?
    """, (organizer_id,)).fetchone()[0] or 0
    
    # Q34: Top Active Users
    stats['top_users'] = conn.execute("""
        SELECT U.First_Name, U.Last_Name, COUNT(B.Booking_ID) as Bookings 
        FROM USER U 
        JOIN BOOKING B ON U.User_ID = B.User_ID 
        JOIN EVENT E ON B.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY U.User_ID 
        ORDER BY Bookings DESC LIMIT 5
    """, (organizer_id,)).fetchall()
    
    # Q35: Revenue by Category
    stats['revenue_by_category'] = conn.execute("""
        SELECT C.Category_Name, SUM(B.Total_Amount) as Revenue
        FROM BOOKING B 
        JOIN EVENT E ON B.Event_ID = E.Event_ID 
        JOIN CATEGORY C ON E.Category_ID = C.Category_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY C.Category_Name
    """, (organizer_id,)).fetchall()
    
    # Q36: Volunteer Hours (Estimated 4h per completed task)
    stats['volunteer_hours'] = conn.execute("""
        SELECT COUNT(*) * 4 
        FROM VOLUNTEER_TASK VT 
        JOIN EVENT E ON VT.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ? AND VT.Status = 'Completed'
    """, (organizer_id,)).fetchone()[0]
    
    # Q37: Lost Revenue (Refunded)
    stats['lost_revenue'] = conn.execute("""
        SELECT IFNULL(SUM(Total_Amount), 0)
        FROM BOOKING B 
        JOIN EVENT E ON B.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ? AND B.Payment_Status = 'Refunded'
    """, (organizer_id,)).fetchone()[0]
    
    # Q38: Speaker Workload
    stats['speaker_workload'] = conn.execute("""
        SELECT S.First_Name, S.Last_Name, COUNT(ES.Event_ID) as Event_Count 
        FROM SPEAKER S 
        JOIN EVENT_SPEAKER ES ON S.Speaker_ID = ES.Speaker_ID 
        JOIN EVENT E ON ES.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY S.Speaker_ID
    """, (organizer_id,)).fetchall()
    
    # Q39: Promo Code Stats - REMOVED: Promo_Code column does not exist in BOOKING
    # Return empty list as promo tracking not available in current schema
    stats['promo_stats'] = []
    
    # Q40: High Refund Events (> 2 refunds)
    stats['high_refund_events'] = conn.execute("""
        SELECT E.Event_Name, COUNT(B.Booking_ID) as Refund_Count 
        FROM EVENT E 
        JOIN BOOKING B ON E.Event_ID = B.Event_ID 
        WHERE E.Organizer_ID = ? AND B.Payment_Status = 'Refunded' 
        GROUP BY E.Event_ID 
        HAVING Refund_Count > 2
    """, (organizer_id,)).fetchall()
    
    # Q46: Most Discussed Events
    stats['most_discussed'] = conn.execute("""
        SELECT E.Event_Name, COUNT(EC.Comment_ID) as Comment_Count 
        FROM EVENT E 
        JOIN EVENT_COMMENT EC ON E.Event_ID = EC.Event_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY E.Event_ID 
        ORDER BY Comment_Count DESC LIMIT 5
    """, (organizer_id,)).fetchall()
    
    # Q54: Cancellation Rate
    stats['cancellation_rate'] = conn.execute("""
        SELECT 
            (CAST(COUNT(CASE WHEN Booking_Status = 'Cancelled' THEN 1 END) AS FLOAT) / NULLIF(COUNT(*), 0)) * 100 
        FROM BOOKING B 
        JOIN EVENT E ON B.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ?
    """, (organizer_id,)).fetchone()[0] or 0
    
    # Q59: Material Engagement (Count per event)
    stats['material_counts'] = conn.execute("""
        SELECT E.Event_Name, COUNT(EM.Material_ID) as Mat_Count 
        FROM EVENT E 
        JOIN EVENT_MATERIAL EM ON E.Event_ID = EM.Event_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY E.Event_ID
    """, (organizer_id,)).fetchall()
    
    # Q70: Speaker Popularity (Avg Attendance of their events)
    # Using Seats Sold as proxy for attendance or just bookings? Using Seats Sold.
    stats['speaker_popularity'] = conn.execute("""
        SELECT S.First_Name, S.Last_Name, AVG(ST.Quantity_Sold) as Avg_Sold 
        FROM SPEAKER S 
        JOIN EVENT_SPEAKER ES ON S.Speaker_ID = ES.Speaker_ID 
        JOIN EVENT E ON ES.Event_ID = E.Event_ID 
        JOIN SEAT_TYPE ST ON E.Event_ID = ST.Event_ID 
        WHERE E.Organizer_ID = ? 
        GROUP BY S.Speaker_ID 
        ORDER BY Avg_Sold DESC
    """, (organizer_id,)).fetchall()
    
    # Q75: Cancelled Event Sponsors
    stats['cancelled_sponsors'] = conn.execute("""
        SELECT S.Name, E.Event_Name 
        FROM SPONSOR S 
        JOIN EVENT_SPONSOR ES ON S.Sponsor_ID = ES.Sponsor_ID 
        JOIN EVENT E ON ES.Event_ID = E.Event_ID 
        WHERE E.Organizer_ID = ? AND E.Status = 'Cancelled'
    """, (organizer_id,)).fetchall()
    
    conn.close()
    return stats

def check_event_conflict(venue_id, event_date, start_time, end_time):
    # Query 49: Scheduling Conflicts
    # Return None if no venue selected (custom location)
    if not venue_id:
        return None
        
    conn = get_db_connection()
    # Check for overlap: (StartA < EndB) and (EndA > StartB)
    try:
        conflict = conn.execute("""
            SELECT Event_Name FROM EVENT 
            WHERE Venue_ID = ? AND Event_Date = ? 
            AND Start_Time < ? AND End_Time > ? AND Status != 'Cancelled'
        """, (venue_id, event_date, end_time, start_time)).fetchone()
        conn.close()
        return conflict[0] if conflict else None
    except Exception as e:
        print(f"Conflict check error: {e}")
        conn.close()
        return None

def get_organizer_ops_reports(organizer_id):
    conn = get_db_connection()
    reports = {}
    
    # Q60: Late Arrivals - SIMPLIFIED: Used_At column not in schema, show used tickets instead
    reports['late_arrivals'] = conn.execute("""
        SELECT E.Event_Name, U.First_Name, U.Last_Name, E.Event_Date, E.Start_Time
        FROM TICKET T
        JOIN BOOKING B ON T.Booking_ID = B.Booking_ID
        JOIN USER U ON B.User_ID = U.User_ID
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        WHERE E.Organizer_ID = ? AND T.Status = 'Used'
        LIMIT 20
    """, (organizer_id,)).fetchall()
    
    # Q63: Volunteer No-Shows (Assigned but not Completed for past events)
    reports['volunteer_no_shows'] = conn.execute("""
        SELECT V.Task_Name, U.First_Name, U.Last_Name, E.Event_Name
        FROM VOLUNTEER_TASK V
        JOIN USER U ON V.Assigned_User_ID = U.User_ID
        JOIN EVENT E ON V.Event_ID = E.Event_ID
        WHERE E.Organizer_ID = ? AND E.Status = 'Completed' 
        AND V.Status = 'Assigned'
    """, (organizer_id,)).fetchall()
    
    # Q71: Bus Driver Contacts
    reports['bus_drivers'] = conn.execute("""
        SELECT T.Driver_Name, T.Vehicle_Number, T.Route_Info, E.Event_Name, E.Event_Date
        FROM TRANSPORT T
        JOIN EVENT E ON T.Event_ID = E.Event_ID
        WHERE E.Organizer_ID = ?
        ORDER BY E.Event_Date DESC
    """, (organizer_id,)).fetchall()
    
    conn.close()
    return reports

def get_admin_financials(page_trans=1, page_inv=1, per_page=10):
    conn = get_db_connection()
    finance = {}
    
    # Q81: Net Revenue (Main KPI)
    finance['net_revenue'] = conn.execute("""
        SELECT 
            (SELECT IFNULL(SUM(Total_Amount), 0) FROM BOOKING WHERE Payment_Status = 'Successful') +
            (SELECT IFNULL(SUM(Total_Amount), 0) FROM MERCH_ORDER WHERE Status != 'Cancelled')
    """).fetchone()[0]
    
    # Q21: Payment Verification (Latest Transactions) - PAGINATED
    query_trans = """
        SELECT B.Booking_ID, U.First_Name, U.Last_Name, B.Total_Amount, B.Payment_Status, B.Booking_Date 
        FROM BOOKING B 
        JOIN USER U ON B.User_ID = U.User_ID 
        ORDER BY B.Booking_Date DESC
    """
    finance['recent_transactions'] = paginate_query(query_trans, page=page_trans, per_page=per_page)
    
    # Q56: High-Value Refunds (> $100 and Pending/Refunded)
    finance['high_refunds'] = conn.execute("""
        SELECT B.Booking_ID, U.Email, B.Total_Amount, B.Booking_Status 
        FROM BOOKING B 
        JOIN USER U ON B.User_ID = U.User_ID 
        WHERE B.Total_Amount > 100 AND B.Payment_Status = 'Refunded'
    """).fetchall()
    
    # Q62: Inventory Valuation - PAGINATED
    query_inv = """
        SELECT Name, Stock_Quantity, Price, (Stock_Quantity * Price) as Total_Value 
        FROM MERCHANDISE 
        ORDER BY Total_Value DESC
    """
    finance['inventory_valuation'] = paginate_query(query_inv, page=page_inv, per_page=per_page)
    
    # Q66: Refund Reasons - REMOVED
    finance['refund_reasons'] = []
    
    # Q67: User Lifetime Value (Top 10)
    finance['user_ltv'] = conn.execute("""
        SELECT U.First_Name, U.Last_Name, U.Email, 
            (IFNULL(SUM(B.Total_Amount), 0) + IFNULL(SUM(M.Total_Amount), 0)) as LTV 
        FROM USER U 
        LEFT JOIN BOOKING B ON U.User_ID = B.User_ID AND B.Payment_Status = 'Successful'
        LEFT JOIN MERCH_ORDER M ON U.User_ID = M.User_ID AND M.Status != 'Cancelled'
        GROUP BY U.User_ID 
        ORDER BY LTV DESC LIMIT 10
    """).fetchall()
    
    # Q68: Zero Feedback Events
    finance['zero_feedback'] = conn.execute("""
        SELECT E.Event_Name, E.Event_Date 
        FROM EVENT E 
        LEFT JOIN EVENT_COMMENT C ON E.Event_ID = C.Event_ID 
        WHERE E.Status = 'Completed' AND C.Comment_ID IS NULL
    """).fetchall()
    
    # Q69: Tax Report
    finance['est_tax'] = (finance['net_revenue'] or 0) * 0.15
    
    conn.close()
    return finance

def get_operations_analytics(page_bus=1, page_scan=1, per_page=10):
    """Comprehensive operations & analytics dashboard (Queries 41, 43-45, 48, 52, 57-58, 61, 64, 72, 74, 76-80)"""
    conn = get_db_connection()
    analytics = {}
    
    # Q41: AOV
    analytics['merch_aov'] = conn.execute("""
        SELECT AVG(Total_Amount) as AOV 
        FROM MERCH_ORDER 
        WHERE Status != 'Cancelled'
    """).fetchone()['AOV'] or 0
    
    # Q43: Bus Utilization - PAGINATED
    query_bus = """
        SELECT 
            T.Vehicle_Number,
            T.Driver_Name,
            T.Capacity,
            COUNT(TB.TB_ID) as Booked,
            ROUND(CAST(COUNT(TB.TB_ID) AS REAL) / T.Capacity * 100, 2) as Utilization_Pct
        FROM TRANSPORT T
        LEFT JOIN TRANSPORT_BOOKING TB ON T.Transport_ID = TB.Transport_ID
        GROUP BY T.Transport_ID
    """
    analytics['bus_utilization'] = paginate_query(query_bus, page=page_bus, per_page=per_page)
    
    # Q44: Monthly Trends
    analytics['monthly_trends'] = conn.execute("""
        SELECT 
            strftime('%Y-%m', Booking_Date) as Month,
            COUNT(*) as Bookings,
            SUM(Total_Amount) as Revenue
        FROM BOOKING
        WHERE Booking_Status = 'Confirmed'
        GROUP BY Month
        ORDER BY Month DESC
        LIMIT 12
    """).fetchall()
    
    # Q45: Top Sponsors
    analytics['top_sponsors'] = conn.execute("""
        SELECT 
            S.Name,
            COUNT(ES.Event_ID) as Events_Sponsored,
            GROUP_CONCAT(DISTINCT ES.Sponsorship_Level) as Levels
        FROM SPONSOR S
        JOIN EVENT_SPONSOR ES ON S.Sponsor_ID = ES.Sponsor_ID
        GROUP BY S.Sponsor_ID
        ORDER BY Events_Sponsored DESC
        LIMIT 10
    """).fetchall()
    
    # Q48: Merchandise Categories
    analytics['merch_categories'] = conn.execute("""
        SELECT Name, SUM(Stock_Quantity) as Total_Stock, Price
        FROM MERCHANDISE
        GROUP BY Name
        ORDER BY Total_Stock DESC
    """).fetchall()
    
    # Q52: Seat Heatmap
    analytics['seat_heatmap'] = conn.execute("""
        SELECT 
            E.Event_Name,
            ST.Type_Name,
            ST.Quantity_Available,
            (ST.Quantity_Available - IFNULL(Booked.Count, 0)) as Remaining
        FROM EVENT E
        JOIN SEAT_TYPE ST ON E.Event_ID = ST.Event_ID
        LEFT JOIN (
            SELECT Event_ID, COUNT(*) as Count 
            FROM BOOKING 
            WHERE Booking_Status = 'Confirmed' 
            GROUP BY Event_ID
        ) Booked ON E.Event_ID = Booked.Event_ID
        WHERE E.Status = 'Upcoming'
        ORDER BY E.Event_Date ASC
        LIMIT 10
    """).fetchall()
    
    # Q57: Payment Methods
    analytics['payment_methods'] = [
        {'Method': 'Credit Card', 'Count': 0, 'Total': 0}
    ]
    
    # Q58: Top Rated Comments
    analytics['top_comments'] = conn.execute("""
        SELECT 
            C.Comment_Text,
            U.First_Name || ' ' || U.Last_Name as User,
            E.Event_Name,
            C.Created_At
        FROM EVENT_COMMENT C
        JOIN USER U ON C.User_ID = U.User_ID
        JOIN EVENT E ON C.Event_ID = E.Event_ID
        ORDER BY LENGTH(C.Comment_Text) DESC
        LIMIT 5
    """).fetchall()
    
    # Q61: Bulk Bookings
    analytics['bulk_bookings'] = conn.execute("""
        SELECT 
            B.Booking_ID,
            U.First_Name || ' ' || U.Last_Name as User,
            E.Event_Name,
            COUNT(T.Ticket_ID) as Ticket_Count
        FROM BOOKING B
        JOIN USER U ON B.User_ID = U.User_ID
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        LEFT JOIN TICKET T ON B.Booking_ID = T.Booking_ID
        GROUP BY B.Booking_ID
        HAVING COUNT(T.Ticket_ID) > 3
        ORDER BY Ticket_Count DESC
        LIMIT 10
    """).fetchall()
    
    # Q64: Online vs Physical
    analytics['online_vs_physical'] = conn.execute("""
        SELECT 
            Venue_Type,
            COUNT(*) as Event_Count,
            SUM(CASE WHEN Status = 'Completed' THEN 1 ELSE 0 END) as Completed
        FROM EVENT
        GROUP BY Venue_Type
    """).fetchall()
    
    # Q72: Payment Failures
    analytics['payment_failures'] = conn.execute("""
        SELECT COUNT(*) as Failed_Count 
        FROM BOOKING 
        WHERE Payment_Status = 'Failed'
    """).fetchone()['Failed_Count']
    
    # Q78: Ticket Scanning Velocity (Mocked/Placeholder as we usually don't have scan logs) - PAGINATED
    # Using Bookings as proxy for "Scanned"
    query_scan = """
        SELECT B.Booking_ID, E.Event_Name, U.Email, B.Booking_Date as Scan_Time 
        FROM BOOKING B
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        JOIN USER U ON B.User_ID = U.User_ID
        WHERE B.Booking_Status = 'Confirmed'
        ORDER BY B.Booking_Date DESC
    """
    analytics['ticket_scanning'] = paginate_query(query_scan, page=page_scan, per_page=per_page)
    
    analytics['peak_hours'] = []
    
    # Q76: User Role Distribution
    analytics['role_distribution'] = conn.execute("""
        SELECT R.Role_Name, COUNT(U.User_ID) as Count
        FROM USER U
        JOIN ROLE R ON U.Role_ID = R.Role_ID
        GROUP BY R.Role_Name
    """).fetchall()
    
    # Q77: Events Nearing Capacity (>80% booked)
    analytics['nearing_capacity'] = conn.execute("""
        SELECT 
            E.Event_Name,
            ST.Quantity_Available as Total_Capacity,
            COUNT(B.Booking_ID) as Booked,
            ROUND(CAST(COUNT(B.Booking_ID) AS REAL) / ST.Quantity_Available * 100, 1) as Fill_Rate
        FROM EVENT E
        JOIN SEAT_TYPE ST ON E.Event_ID = ST.Event_ID
        LEFT JOIN BOOKING B ON E.Event_ID = B.Event_ID AND B.Booking_Status = 'Confirmed'
        WHERE E.Status = 'Upcoming'
        GROUP BY E.Event_ID, ST.Type_ID
        HAVING Fill_Rate > 80
        ORDER BY Fill_Rate DESC
    """).fetchall()
    
    # Q78: Double-Booking Conflicts (Users booked to overlapping events)
    analytics['double_bookings'] = conn.execute("""
        SELECT 
            U.First_Name || ' ' || U.Last_Name as User,
            E1.Event_Name as Event1,
            E2.Event_Name as Event2
        FROM BOOKING B1
        JOIN BOOKING B2 ON B1.User_ID = B2.User_ID AND B1.Booking_ID < B2.Booking_ID
        JOIN USER U ON B1.User_ID = U.User_ID
        JOIN EVENT E1 ON B1.Event_ID = E1.Event_ID
        JOIN EVENT E2 ON B2.Event_ID = E2.Event_ID
        WHERE E1.Event_Date = E2.Event_Date 
            AND E1.Start_Time < E2.End_Time 
            AND E1.End_Time > E2.Start_Time
        LIMIT 10
    """).fetchall()
    
    # Q79: Cross-Selling Opportunities (Users who booked events but no merch)
    analytics['cross_sell'] = conn.execute("""
        SELECT 
            U.First_Name || ' ' || U.Last_Name as User,
            U.Email,
            COUNT(B.Booking_ID) as Events_Booked
        FROM USER U
        JOIN BOOKING B ON U.User_ID = B.User_ID
        LEFT JOIN MERCH_ORDER M ON U.User_ID = M.User_ID
        WHERE M.Order_ID IS NULL
        GROUP BY U.User_ID
        HAVING Events_Booked > 0
        ORDER BY Events_Booked DESC
        LIMIT 20
    """).fetchall()
    
    # Q80: Ticket Scanning Velocity - SIMPLIFIED: Used_At column not in schema
    analytics['scanning_velocity'] = conn.execute("""
        SELECT 
            E.Event_Name,
            COUNT(T.Ticket_ID) as Total_Tickets,
            SUM(CASE WHEN T.Status = 'Used' THEN 1 ELSE 0 END) as Scanned
        FROM EVENT E
        JOIN BOOKING B ON E.Event_ID = B.Event_ID
        JOIN TICKET T ON B.Booking_ID = T.Booking_ID
        WHERE E.Status IN ('Ongoing', 'Completed')
        GROUP BY E.Event_ID
        ORDER BY E.Event_Date DESC
        LIMIT 10
    """).fetchall()
    
    conn.close()
    return analytics
    
    conn.close()
    return analytics

def get_qa_metrics(page_seat=1, page_cat=1, page_cert=1, page_vol=1, per_page=10):
    """Quality Assurance Dashboard (Queries 17, 50, 55, 79)"""
    conn = get_db_connection()
    qa = {}
    
    # Q17: Seat Selection Detail - PAGINATED
    query_seat = """
        SELECT 
            E.Event_Name,
            E.Event_Date,
            ST.Type_Name,
            ST.Quantity_Available,
            ST.Quantity_Sold,
            (ST.Quantity_Available - ST.Quantity_Sold) as Available,
            ST.Price
        FROM EVENT E
        JOIN SEAT_TYPE ST ON E.Event_ID = ST.Event_ID
        WHERE E.Status = 'Upcoming'
        ORDER BY E.Event_Date ASC, ST.Type_Name
    """
    qa['seat_details'] = paginate_query(query_seat, page=page_seat, per_page=per_page)
    
    # Q50: Category Ratings - PAGINATED
    query_cat = """
        SELECT 
            C.Category_Name,
            COUNT(DISTINCT E.Event_ID) as Total_Events,
            COUNT(DISTINCT B.Booking_ID) as Total_Bookings,
            ROUND(CAST(COUNT(DISTINCT B.Booking_ID) AS REAL) / COUNT(DISTINCT E.Event_ID), 2) as Avg_Bookings_Per_Event,
            COUNT(DISTINCT EC.Comment_ID) as Total_Comments
        FROM CATEGORY C
        LEFT JOIN EVENT E ON C.Category_ID = E.Category_ID
        LEFT JOIN BOOKING B ON E.Event_ID = B.Event_ID AND B.Booking_Status = 'Confirmed'
        LEFT JOIN EVENT_COMMENT EC ON E.Event_ID = EC.Event_ID
        GROUP BY C.Category_ID
        ORDER BY Avg_Bookings_Per_Event DESC
    """
    qa['category_ratings'] = paginate_query(query_cat, page=page_cat, per_page=per_page)
    
    # Q55: Certificate Eligibility - PAGINATED
    query_cert = """
        SELECT 
            U.User_ID,
            U.First_Name || ' ' || U.Last_Name as User_Name,
            U.Email,
            E.Event_ID,
            E.Event_Name,
            E.Event_Date,
            B.Booking_ID
        FROM BOOKING B
        JOIN USER U ON B.User_ID = U.User_ID
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        LEFT JOIN CERTIFICATE C ON B.User_ID = C.User_ID AND B.Event_ID = C.Event_ID
        WHERE E.Status = 'Completed'
            AND B.Booking_Status = 'Confirmed'
            AND C.Cert_ID IS NULL
        ORDER BY E.Event_Date DESC
    """
    qa['certificate_eligible'] = paginate_query(query_cert, page=page_cert, per_page=per_page)

    # Volunteer Certificate Eligibility - PAGINATED
    query_vol = """
        SELECT 
            U.User_ID,
            U.First_Name || ' ' || U.Last_Name as User_Name,
            U.Email,
            E.Event_ID,
            E.Event_Name,
            E.Event_Date,
            VT.Task_Name,
            VT.Task_ID
        FROM VOLUNTEER_TASK VT
        JOIN USER U ON VT.Assigned_User_ID = U.User_ID
        JOIN EVENT E ON VT.Event_ID = E.Event_ID
        LEFT JOIN CERTIFICATE C ON U.User_ID = C.User_ID AND E.Event_ID = C.Event_ID
        WHERE (VT.Status = 'Completed' OR VT.Status = 'Assigned')
            AND E.Status = 'Completed' 
            AND C.Cert_ID IS NULL
        ORDER BY E.Event_Date DESC
    """
    qa['volunteer_cert_eligible'] = paginate_query(query_vol, page=page_vol, per_page=per_page)
    
    # Q79: Data Quality (Double Bookings)
    qa['data_quality'] = conn.execute("""
        SELECT B.Booking_ID, U.Email, E.Event_Name, COUNT(*) as Count
        FROM BOOKING B
        JOIN USER U ON B.User_ID = U.User_ID
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        GROUP BY B.User_ID, B.Event_ID
        HAVING Count > 1
    """).fetchall()
    
    conn.close()
    return qa

def get_volunteer_task_details(user_id, event_id):
    conn = get_db_connection()
    task = conn.execute("""
        SELECT Task_Name, Description 
        FROM VOLUNTEER_TASK 
        WHERE Assigned_User_ID = ? AND Event_ID = ?
    """, (user_id, event_id)).fetchone()
    conn.close()
    return task

def get_certificate_by_id(cert_id):
    conn = get_db_connection()
    cert = conn.execute("""
        SELECT C.*, U.First_Name, U.Last_Name, E.Event_Name, E.Event_Date, E.Certificate_Color, E.Certificate_Style 
        FROM CERTIFICATE C
        JOIN USER U ON C.User_ID = U.User_ID
        JOIN EVENT E ON C.Event_ID = E.Event_ID
        WHERE C.Cert_ID = ?
    """, (cert_id,)).fetchone()
    conn.close()
    return cert

def generate_event_seats(event_id):
    conn = get_db_connection()
    try:
        # Get Event Venue info
        event = conn.execute("""
            SELECT E.Event_ID, E.Venue_ID, V.Total_Rows, V.Total_Columns, V.Capacity_VIP
            FROM EVENT E
            JOIN VENUE V ON E.Venue_ID = V.Venue_ID
            WHERE E.Event_ID = ?
        """, (event_id,)).fetchone()
        
        if not event or not event['Total_Rows']:
            print(f"DEBUG: Event: {dict(event) if event else 'None'}")
            return False, "Venue information missing"
            
        rows = event['Total_Rows']
        cols = event['Total_Columns']
        
        # Create Default Seat Types if none exist
        # We can implement tiered pricing based on rows later (e.g. front rows VIP)
        # For now, let's make first 2 rows VIP if VIP capacity > 0
        
        type_vip = conn.execute("SELECT Type_ID FROM SEAT_TYPE WHERE Event_ID=? AND Type_Name='VIP'", (event_id,)).fetchone()
        if not type_vip:
            conn.execute("INSERT INTO SEAT_TYPE (Event_ID, Type_Name, Price, Quantity_Available) VALUES (?, 'VIP', 100.0, ?)", (event_id, 0)) # Qty updated later
            type_vip_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        else:
            type_vip_id = type_vip['Type_ID']
            
        type_std = conn.execute("SELECT Type_ID FROM SEAT_TYPE WHERE Event_ID=? AND Type_Name='General'", (event_id,)).fetchone()
        if not type_std:
            conn.execute("INSERT INTO SEAT_TYPE (Event_ID, Type_Name, Price, Quantity_Available) VALUES (?, 'General', 50.0, ?)", (event_id, 0))
            type_std_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        else:
            type_std_id = type_std['Type_ID']
            
        # Generate Seats
        # Rows: A, B, C...
        import string
        row_labels = string.ascii_uppercase # A-Z
        # If more than 26 rows, use AA, AB... (handled simply for now)
        
        seats_batch = []
        vip_count = 0
        std_count = 0
        
        for r in range(rows):
            # Label: A, B, ... Z, AA, AB...
            if r < 26:
                r_label = row_labels[r]
            else:
                r_label = 'Z' + str(r) # Fallback simple labeling
                
            # Determine Type (First 2 rows VIP)
            if r < 2:
                t_id = type_vip_id
                vip_count += cols
            else:
                t_id = type_std_id
                std_count += cols
                
            for c in range(1, cols + 1):
                seat_num = f"{r_label}{c}"
                seats_batch.append((event_id, seat_num, t_id, 'Available'))
                
        # Bulk Insert
        conn.executemany("INSERT INTO SEAT (Event_ID, Seat_Number, Type_ID, Status) VALUES (?, ?, ?, ?)", seats_batch)
        
        # Update Seat Type Quantities
        conn.execute("UPDATE SEAT_TYPE SET Quantity_Available = ? WHERE Type_ID = ?", (vip_count, type_vip_id))
        conn.execute("UPDATE SEAT_TYPE SET Quantity_Available = ? WHERE Type_ID = ?", (std_count, type_std_id))
        
        conn.commit()
        return True, f"Generated {len(seats_batch)} seats."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_event_seat_layout(event_id):
    conn = get_db_connection()
    seats = conn.execute("""
        SELECT S.*, T.Type_Name, T.Price 
        FROM SEAT S
        JOIN SEAT_TYPE T ON S.Type_ID = T.Type_ID
        WHERE S.Event_ID = ?
        ORDER BY S.Seat_ID
    """, (event_id,)).fetchall()
    
    # Also get venue dimensions to help frontend grid
    venue = conn.execute("""
        SELECT V.Total_Rows, V.Total_Columns 
        FROM EVENT E JOIN VENUE V ON E.Venue_ID = V.Venue_ID 
        WHERE E.Event_ID = ?
    """, (event_id,)).fetchone()
    
    conn.close()
    return seats, venue    

def get_event_volunteers(event_id):
    conn = get_db_connection()
    volunteers = conn.execute("""
        SELECT VT.*, U.First_Name, U.Last_Name, U.Email 
        FROM VOLUNTEER_TASK VT
        LEFT JOIN USER U ON VT.Assigned_User_ID = U.User_ID
        WHERE VT.Event_ID = ?
    """, (event_id,)).fetchall()
    conn.close()
    return volunteers

def add_volunteer_task_by_email(event_id, email, task_name, description):
    conn = get_db_connection()
    try:
        user = conn.execute("SELECT User_ID FROM USER WHERE Email = ?", (email,)).fetchone()
        if not user:
            return False, "User not found with that email."
            
        conn.execute("""
            INSERT INTO VOLUNTEER_TASK (Event_ID, Task_Name, Description, Status, Assigned_User_ID)
            VALUES (?, ?, ?, 'Assigned', ?)
        """, (event_id, task_name, description, user['User_ID']))
        conn.commit()
        return True, "Volunteer assigned successfully."
    except Exception as e:
        print(f"Error adding volunteer: {e}")
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

if __name__ == '__main__':
    init_db()




def set_reset_token(email, token):
    conn = get_db_connection()
    # Expires in 1 hour
    conn.execute("UPDATE USER SET Reset_Token = ?, Token_Expiry = datetime('now', '+1 hour') WHERE Email = ?", (token, email))
    conn.commit()
    conn.close()

def verify_reset_token(token):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM USER WHERE Reset_Token = ? AND Token_Expiry > datetime('now')", (token,)).fetchone()
    conn.close()
    return user

def update_password(user_id, new_password):
    conn = get_db_connection()
    conn.execute("UPDATE USER SET Password = ?, Reset_Token = NULL, Token_Expiry = NULL WHERE User_ID = ?", (new_password, user_id))
    conn.commit()
    conn.close()
    return True


def update_user_profile(user_id, first_name, last_name, email, phone_number=None, bio=None, profile_picture=None):
    conn = get_db_connection()
    try:
        # Build query dynamically based on provided fields
        query = "UPDATE USER SET First_Name = ?, Last_Name = ?, Email = ?"
        params = [first_name, last_name, email]
        
        if phone_number is not None:
             query += ", Phone_Number = ?"
             params.append(phone_number)
             
        if bio is not None:
             query += ", Bio = ?"
             params.append(bio)
             
        if profile_picture is not None:
             query += ", Profile_Picture = ?"
             params.append(profile_picture)
             
        query += " WHERE User_ID = ?"
        params.append(user_id)
        
        conn.execute(query, params)
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Update profile error: {e}")
        return False
    finally:
        conn.close()


def get_user_speaker_applications(user_id):
    conn = get_db_connection()
    apps = conn.execute("SELECT sa.*, e.Event_Name, e.Event_Date FROM SPEAKER_APPLICATION sa JOIN EVENT e ON sa.Event_ID = e.Event_ID WHERE sa.User_ID = ? ORDER BY sa.Application_Date DESC", (user_id,)).fetchall()
    conn.close()
    return apps


def create_speaker_application(user_id, event_id, bio, cv_path, message):
    conn = get_db_connection()
    try:
        # Check if already applied
        existing = conn.execute("SELECT 1 FROM SPEAKER_APPLICATION WHERE User_ID=? AND Event_ID=?", (user_id, event_id)).fetchone()
        if existing:
            return False
            
        conn.execute("INSERT INTO SPEAKER_APPLICATION (User_ID, Event_ID, Bio, Message, CV_Path) VALUES (?, ?, ?, ?, ?)",
                     (user_id, event_id, bio, message, cv_path))
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Error creating speaker application: {e}")
        return False
    finally:
        conn.close()

def get_event_speaker_applications(event_id):
    conn = get_db_connection()
    apps = conn.execute("""
        SELECT sa.*, u.First_Name, u.Last_Name, u.Email, u.Profile_Picture
        FROM SPEAKER_APPLICATION sa
        JOIN USER u ON sa.User_ID = u.User_ID
        WHERE sa.Event_ID = ?
        ORDER BY sa.Application_Date DESC
    """, (event_id,)).fetchall()
    conn.close()
    return apps

def update_speaker_application_status(app_id, status):
    conn = get_db_connection()
    try:
        conn.execute("UPDATE SPEAKER_APPLICATION SET Status=? WHERE Application_ID=?", (status, app_id))
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Error updating application status: {e}")
        return False
    finally:
        conn.close()





def get_speaker_opportunity_events(page=1, per_page=15):
    """Get speaker opportunity events with pagination."""
    query = """
    SELECT E.Event_ID, E.Event_Name, E.Event_Date, E.Poster_Image, E.Description, E.Venue_Type, C.Category_Name
    FROM EVENT E
    JOIN CATEGORY C ON E.Category_ID = C.Category_ID
    WHERE E.Status = 'Upcoming' AND E.Event_Date >= DATE('now') AND E.Allow_Speaker_Applications = 1
    ORDER BY E.Event_Date ASC
    """
    return paginate_query(query, params=None, page=page, per_page=per_page)

def create_organizer_profile(user_id, company_name, category, description, website_link, logo_path=None):
    conn = get_db_connection()
    try:
        conn.execute("""
            INSERT INTO ORGANIZER_PROFILE (User_ID, Company_Name, Category, Description, Website_Link, Logo_Path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, company_name, category, description, website_link, logo_path))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False # Already exists
    except sqlite3.Error as e:
        print(f"Error creating organizer profile: {e}")
        return False
    finally:
        conn.close()

def get_organizer_profile(user_id):
    conn = get_db_connection()
    profile = conn.execute("SELECT * FROM ORGANIZER_PROFILE WHERE User_ID = ?", (user_id,)).fetchone()
    conn.close()
    return profile

def update_organizer_profile(user_id, company_name, category, description, website_link, logo_path=None):
    conn = get_db_connection()
    try:
        query = """
            UPDATE ORGANIZER_PROFILE 
            SET Company_Name = ?, Category = ?, Description = ?, Website_Link = ?
        """
        params = [company_name, category, description, website_link]
        
        if logo_path:
            query += ", Logo_Path = ?"
            params.append(logo_path)
            
        query += " WHERE User_ID = ?"
        params.append(user_id)
        
        conn.execute(query, params)
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Error updating organizer profile: {e}")
        return False
    finally:
        conn.close()

# --- Analytics & Reporting ---

def get_speaker_analytics(organizer_id):
    conn = get_db_connection()
    # Aggregating speaker performance based on events they spoke at
    query = """
    SELECT 
        S.Speaker_ID,
        S.First_Name || ' ' || S.Last_Name as Speaker_Name,
        COUNT(DISTINCT ES.Event_ID) as Event_Count,
        COALESCE(AVG(EC.Rating), 0) as Avg_Rating,
        COALESCE(SUM(B.Total_Amount), 0) as Revenue_Impact, -- Rough estimate based on event revenue
        COUNT(DISTINCT B.Booking_ID) as Total_Attendees
    FROM SPEAKER S
    JOIN EVENT_SPEAKER ES ON S.Speaker_ID = ES.Speaker_ID
    JOIN EVENT E ON ES.Event_ID = E.Event_ID
    LEFT JOIN EVENT_COMMENT EC ON E.Event_ID = EC.Event_ID
    LEFT JOIN BOOKING B ON E.Event_ID = B.Event_ID AND B.Booking_Status = 'Confirmed'
    WHERE E.Organizer_ID = ?
    GROUP BY S.Speaker_ID
    ORDER BY Avg_Rating DESC
    """
    stats = conn.execute(query, (organizer_id,)).fetchall()
    conn.close()
    return stats

def get_top_performing_events(limit=5):
    conn = get_db_connection()
    # Score = 70% Revenue + 30% Avg Rating (normalized to 100 scale for simplicity sake)
    # Here just simple ordering by revenue for MVP 'Trending'
    query = """
    SELECT 
        E.Event_ID, E.Event_Name, E.Event_Date, E.Poster_Image,
        (SELECT COUNT(*) FROM BOOKING B WHERE B.Event_ID = E.Event_ID AND B.Booking_Status='Confirmed') as Attendee_Count,
        COALESCE(AVG(EC.Rating), 0) as Avg_Rating,
        OP.Logo_Path as Organizer_Logo
    FROM EVENT E
    LEFT JOIN EVENT_COMMENT EC ON E.Event_ID = EC.Event_ID
    LEFT JOIN ORGANIZER_PROFILE OP ON E.Organizer_ID = OP.User_ID
    WHERE E.Status = 'Upcoming' OR E.Status = 'Ongoing'
    GROUP BY E.Event_ID
    ORDER BY Attendee_Count DESC, Avg_Rating DESC
    LIMIT ?
    """
    events = conn.execute(query, (limit,)).fetchall()
    conn.close()
    return events

def get_invoice_details(booking_id):
    conn = get_db_connection()
    # Booking + Event + User Info
    booking_query = """
    SELECT 
        B.Booking_ID, B.Booking_Date, B.Total_Amount, B.Payment_Status,
        E.Event_Name, E.Event_Date, E.Location_Address,
        U.First_Name || ' ' || U.Last_Name as User_Name, U.Email,
        OP.Company_Name as Organizer_Company,
        TR.Route_Info as Transport_Route, TR.Vehicle_Number
    FROM BOOKING B
    JOIN EVENT E ON B.Event_ID = E.Event_ID
    JOIN USER U ON B.User_ID = U.User_ID
    JOIN USER Org ON E.Organizer_ID = Org.User_ID
    LEFT JOIN ORGANIZER_PROFILE OP ON Org.User_ID = OP.User_ID
    LEFT JOIN TRANSPORT_BOOKING TB ON B.Booking_ID = TB.Booking_ID
    LEFT JOIN TRANSPORT TR ON TB.Transport_ID = TR.Transport_ID
    WHERE B.Booking_ID = ?
    """
    booking = conn.execute(booking_query, (booking_id,)).fetchone()
    
    if not booking:
        conn.close()
        return None
        
    items_query = """
    SELECT T.Ticket_Code, ST.Type_Name, ST.Price 
    FROM TICKET T
    JOIN SEAT S ON T.Seat_ID = S.Seat_ID
    JOIN SEAT_TYPE ST ON S.Type_ID = ST.Type_ID
    WHERE T.Booking_ID = ?
    """
    items = conn.execute(items_query, (booking_id,)).fetchall()
    
    conn.close()
    return {'booking': booking, 'items': items}

# --- Event Team Management ---

def get_event_team_members(event_id):
    conn = get_db_connection()
    # Team members are primarily those with assigned volunteer tasks
    query = """
    SELECT 
        U.User_ID, U.First_Name, U.Last_Name, U.Email, U.Profile_Picture,
        VT.Task_Name, VT.Status as Task_Status
    FROM VOLUNTEER_TASK VT
    JOIN USER U ON VT.Assigned_User_ID = U.User_ID
    WHERE VT.Event_ID = ?
    ORDER BY U.Last_Name
    """
    members = conn.execute(query, (event_id,)).fetchall()
    conn.close()
    return members

def search_users_for_assignment(query):
    conn = get_db_connection()
    sql = """
    SELECT User_ID, First_Name, Last_Name, Email, Profile_Picture 
    FROM USER 
    WHERE (Email LIKE ? OR First_Name LIKE ? OR Last_Name LIKE ?)
    AND Role_ID = 1 -- Only Students/Volunteers
    LIMIT 10
    """
    search_term = f"%{query}%"
    users = conn.execute(sql, (search_term, search_term, search_term)).fetchall()
    conn.close()
    return users

# --- Payment & Refunds ---

def create_refund_request(booking_id, user_id, reason):
    conn = get_db_connection()
    try:
        # Business Rule: Refund allowed only if event > 3 days away
        # But wait, checking date requires comparing Event_Date with Now.
        # SQLite: julianday(Event_Date) - julianday('now') > 3
        
        check_q = """
        SELECT E.Event_Date, B.Booking_Status 
        FROM BOOKING B
        JOIN EVENT E ON B.Event_ID = E.Event_ID
        WHERE B.Booking_ID = ? AND B.User_ID = ?
        """
        booking = conn.execute(check_q, (booking_id, user_id)).fetchone()
        
        if not booking:
            return False, "Booking not found."
            
        if booking['Booking_Status'] == 'Cancelled':
            return False, "Booking already cancelled."
            
        # Date Logic (Assuming YYYY-MM-DD)
        event_date_str = booking['Event_Date']
        event_date = datetime.strptime(event_date_str, '%Y-%m-%d')
        days_diff = (event_date - datetime.now()).days
        
        if days_diff < 3:
            return False, "Refunds only allowed 3 days before event."
            
        conn.execute("INSERT INTO REFUND_REQUEST (Booking_ID, User_ID, Reason) VALUES (?, ?, ?)", 
                     (booking_id, user_id, reason))
        conn.commit()
        return True, "Refund request submitted."
    except Exception as e:
        print(f"Refund Request Error: {e}")
        return False, str(e)
    finally:
        conn.close()

def get_pending_refunds():
    conn = get_db_connection()
    query = """
    SELECT R.*, U.First_Name, U.Last_Name, E.Event_Name, B.Total_Amount
    FROM REFUND_REQUEST R
    JOIN USER U ON R.User_ID = U.User_ID
    JOIN BOOKING B ON R.Booking_ID = B.Booking_ID
    JOIN EVENT E ON B.Event_ID = E.Event_ID
    WHERE R.Status = 'Pending'
    ORDER BY R.Request_Date ASC
    """
    refunds = conn.execute(query).fetchall()
    conn.close()
    return refunds

def _release_booking(conn, booking_id):
    """Cancel a booking's tickets and put its seats back on sale."""
    sold = conn.execute(
        "SELECT S.Type_ID, COUNT(*) AS n FROM TICKET T JOIN SEAT S ON S.Seat_ID = T.Seat_ID "
        "WHERE T.Booking_ID = ? GROUP BY S.Type_ID", (booking_id,)).fetchall()
    for row in sold:
        conn.execute("UPDATE SEAT_TYPE SET Quantity_Sold = Quantity_Sold - ? WHERE Type_ID = ?",
                     (row['n'], row['Type_ID']))
    conn.execute("UPDATE SEAT SET Status = 'Available' WHERE Seat_ID IN "
                 "(SELECT Seat_ID FROM TICKET WHERE Booking_ID = ?)", (booking_id,))
    conn.execute("UPDATE TICKET SET Status = 'Cancelled' WHERE Booking_ID = ?", (booking_id,))

def process_refund(request_id, status):
    # status: 'Approved' or 'Rejected'
    conn = get_db_connection()
    try:
        req = conn.execute("SELECT Booking_ID FROM REFUND_REQUEST WHERE Request_ID=?", (request_id,)).fetchone()
        if not req: return False
        
        decided = conn.execute(
            "UPDATE REFUND_REQUEST SET Status = ? WHERE Request_ID = ? AND Status = 'Pending'",
            (status, request_id)).rowcount
        if not decided:
            return False  # A decided request cannot change
        
        if status == 'Approved':
            cancelled = conn.execute(
                "UPDATE BOOKING SET Booking_Status='Cancelled', Payment_Status="
                "CASE WHEN Payment_Status='Successful' THEN 'Refunded' ELSE Payment_Status END "
                "WHERE Booking_ID=? AND Booking_Status!='Cancelled'", (req['Booking_ID'],)).rowcount
            # Release only once: the seats may have been sold again since.
            if cancelled:
                _release_booking(conn, req['Booking_ID'])
            
        conn.commit()
        return True
    except Exception as e:
        print(f"Process Refund Error: {e}")
        return False
    finally:
        conn.close()

# --- PAGINATION HELPER ---

def paginate_query(base_query, params=None, page=1, per_page=15):
    """
    Generic pagination helper for SQL queries.
    
    Args:
        base_query: SQL query without LIMIT/OFFSET (should include ORDER BY)
        params: Tuple of query parameters (or None)
        page: Current page number (1-indexed)
        per_page: Number of items per page (default 15)
    
    Returns:
        Dictionary with:
        - items: List of result rows
        - page: Current page number
        - per_page: Items per page
        - total: Total number of items
        - pages: Total number of pages
        - has_prev: Boolean if previous page exists
        - has_next: Boolean if next page exists
    """
    conn = get_db_connection()
    
    # Ensure page is at least 1
    page = max(1, page)
    
    # Get total count
    # Extract the main query without ORDER BY for counting
    count_query = base_query
    if 'ORDER BY' in count_query.upper():
        count_query = count_query[:count_query.upper().rfind('ORDER BY')]
    
    # Wrap in COUNT query
    count_query = f"SELECT COUNT(*) as total FROM ({count_query})"
    
    if params:
        total = conn.execute(count_query, params).fetchone()['total']
    else:
        total = conn.execute(count_query).fetchone()['total']
    
    # Calculate pagination metadata
    total_pages = (total + per_page - 1) // per_page  # Ceiling division
    total_pages = max(1, total_pages)  # At least 1 page
    
    # Ensure page doesn't exceed total pages
    page = min(page, total_pages)
    
    # Calculate offset
    offset = (page - 1) * per_page
    
    # Execute paginated query
    paginated_query = f"{base_query} LIMIT ? OFFSET ?"
    
    if params:
        items = conn.execute(paginated_query, params + (per_page, offset)).fetchall()
    else:
        items = conn.execute(paginated_query, (per_page, offset)).fetchall()
    
    conn.close()
    
    return {
        'rows': items,
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': total_pages,
        'has_prev': page > 1,
        'has_next': page < total_pages
    }

def delete_event(event_id):
    conn = get_db_connection()
    try:
        # Cascading Delete Order due to ON DELETE RESTRICT
        
        # 1. Tickets (via Booking or Seat) - Delete tickets for this event's bookings
        # Get bookings first
        bookings = conn.execute("SELECT Booking_ID FROM BOOKING WHERE Event_ID = ?", (event_id,)).fetchall()
        booking_ids = [b['Booking_ID'] for b in bookings]
        
        if booking_ids:
            # Delete Tickets (Ticket -> Booking)
            # Create placeholders string
            placeholders = ','.join(['?'] * len(booking_ids))
            conn.execute(f"DELETE FROM TICKET WHERE Booking_ID IN ({placeholders})", booking_ids)
            
            # 2. Transport Bookings
            conn.execute(f"DELETE FROM TRANSPORT_BOOKING WHERE Booking_ID IN ({placeholders})", booking_ids)
            
            # 3. Online Payment Logs
            conn.execute(f"DELETE FROM ONLINE_PAYMENT_LOG WHERE Booking_ID IN ({placeholders})", booking_ids)
            
            # 4. Refund Requests
            conn.execute(f"DELETE FROM REFUND_REQUEST WHERE Booking_ID IN ({placeholders})", booking_ids)
            
            # 5. Bookings themselves
            conn.execute("DELETE FROM BOOKING WHERE Event_ID = ?", (event_id,))

        # 6. Seats & Seat Types
        conn.execute("DELETE FROM SEAT WHERE Event_ID = ?", (event_id,))
        conn.execute("DELETE FROM SEAT_TYPE WHERE Event_ID = ?", (event_id,))
        
        # 8-15. Other dependencies
        conn.execute("DELETE FROM EVENT_SPEAKER WHERE Event_ID = ?", (event_id,))
        conn.execute("DELETE FROM EVENT_SPONSOR WHERE Event_ID = ?", (event_id,))
        conn.execute("DELETE FROM EVENT_MATERIAL WHERE Event_ID = ?", (event_id,))
        conn.execute("DELETE FROM EVENT_COMMENT WHERE Event_ID = ?", (event_id,))
        conn.execute("DELETE FROM VOLUNTEER_TASK WHERE Event_ID = ?", (event_id,))
        conn.execute("DELETE FROM CERTIFICATE WHERE Event_ID = ?", (event_id,))
        
        # Transport (if linked to event)
        conn.execute("DELETE FROM TRANSPORT WHERE Event_ID = ?", (event_id,))
        
        # Speaker Applications
        conn.execute("DELETE FROM SPEAKER_APPLICATION WHERE Event_ID = ?", (event_id,))
        
        # Finally, the Event
        conn.execute("DELETE FROM EVENT WHERE Event_ID = ?", (event_id,))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error deleting event {event_id}: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_all_events_admin(page=1, per_page=15):
    """Get all events for admin management with pagination."""
    query = "SELECT E.*, U.First_Name || ' ' || U.Last_Name as Organizer_Name FROM EVENT E JOIN USER U ON E.Organizer_ID=U.User_ID ORDER BY E.Event_Date DESC"
    return paginate_query(query, params=None, page=page, per_page=per_page)
