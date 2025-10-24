import sqlite3
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# 🔹 Database config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///wellnesscare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ================= TABLES ================= #
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # "doctor" / "patient"

class Hospital(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospital.id'))
    availability = db.Column(db.String(100), nullable=False)
    hospital = db.relationship('Hospital', backref=db.backref('doctors', lazy=True))

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'))
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospital.id'))
    date = db.Column(db.String(50), nullable=False)
    time = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default="Pending")

# Create tables if not exist
with app.app_context():
    db.create_all()

    # ================= PRE-POPULATE DATABASE ================= #
    if Hospital.query.count() == 0:
        hospital1 = Hospital(name="City Hospital", address="123 Main St, City")
        hospital2 = Hospital(name="Sunshine Clinic", address="456 Sunshine Rd, City")
        db.session.add_all([hospital1, hospital2])
        db.session.commit()

    if Doctor.query.count() == 0:
        city_hospital = Hospital.query.filter_by(name="City Hospital").first()
        sunshine_clinic = Hospital.query.filter_by(name="Sunshine Clinic").first()

        doctor1 = Doctor(name="Dr. Ramesh", specialization="Cardiology", hospital_id=city_hospital.id, availability="Mon-Fri 9am-5pm")
        doctor2 = Doctor(name="Dr. Anjali", specialization="Neurology", hospital_id=sunshine_clinic.id, availability="Tue-Thu 10am-4pm")
        doctor3 = Doctor(name="Dr. Kumar", specialization="Orthopedics", hospital_id=city_hospital.id, availability="Mon, Wed, Fri 11am-3pm")

        db.session.add_all([doctor1, doctor2, doctor3])
        db.session.commit()

# ================= ROUTES ================= #
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/features')
def features():
    return render_template("features.html")

@app.route('/services')
def services():
    return render_template("services.html")

@app.route('/careers')
def careers():
    return render_template("careers.html")

@app.route('/contact')
def contact():
    return render_template("contact.html")

# 🔹 Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['username']
        password = request.form['password']
        role = request.form['role']

        user = User.query.filter_by(email=email, role=role).first()
        if user and user.password == password:
            if role == "patient":
                return redirect(url_for('patient_dashboard', user_id=user.id))
            elif role == "doctor":
                return redirect(url_for('doctor_dashboard', user_id=user.id))
        else:
            return "❌ Invalid credentials or role!"
    return render_template("login.html")

# 🔹 Logout
@app.route('/logout')
def logout():
    return redirect(url_for('home'))

# 🔹 Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname = request.form['fullname']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        role = request.form['role']

        if password != confirm_password:
            return "❌ Passwords do not match!"

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return "❌ User with this email already exists!"

        new_user = User(name=fullname, email=email, password=password, role=role)
        db.session.add(new_user)
        db.session.commit()

        # ✅ Auto-create a Doctor record if registering as a doctor
        if role == "doctor":
            # You can assign any default hospital (first one) or create new logic
            default_hospital = Hospital.query.first()
            new_doctor = Doctor(
                name=fullname,
                specialization="General",  # Default specialization
                hospital_id=default_hospital.id if default_hospital else None,
                availability="Mon-Fri 9am-5pm"
            )
            db.session.add(new_doctor)
            db.session.commit()

        return redirect(url_for('login'))

    return render_template("register.html")
# 🔹 Admin Dashboard
@app.route('/admin')
def admin_dashboard():
    hospitals = Hospital.query.all()
    doctors = Doctor.query.all()
    return render_template("admin_dashboard.html", hospitals=hospitals, doctors=doctors)

# 🔹 Add Hospital
@app.route('/add_hospital', methods=['POST'])
def add_hospital():
    name = request.form.get('name')
    address = request.form.get('address')

    if not name or not address:
        return "❌ Hospital name and address are required!"

    new_hospital = Hospital(name=name, address=address)
    db.session.add(new_hospital)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

# 🔹 Add Doctor
@app.route('/add_doctor', methods=['POST'])
def add_doctor():
    name = request.form['name']
    specialization = request.form['specialization']
    hospital_id = request.form['hospital_id']
    availability = request.form['availability']

    new_doctor = Doctor(
        name=name,
        specialization=specialization,
        hospital_id=hospital_id,
        availability=availability
    )
    db.session.add(new_doctor)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

# 🔹 View Doctors (for a selected hospital)
@app.route('/view_doctors/<int:user_id>/<int:hospital_id>')
def view_doctors(user_id, hospital_id):
    hospital = Hospital.query.get_or_404(hospital_id)
    doctors = Doctor.query.filter_by(hospital_id=hospital_id).all()

    message = None
    if not doctors:
        message = "No doctors available for this hospital."

    return render_template(
        "view_doctors.html",
        hospital=hospital,
        doctors=doctors,
        message=message,
        user_id=user_id
    )

# 🔹 Patient Dashboard
@app.route('/patient_dashboard/<int:user_id>')
def patient_dashboard(user_id):
    user = User.query.get_or_404(user_id)
    hospitals = Hospital.query.all()
    return render_template("patient_dashboard.html", patient=user, hospitals=hospitals)

# 🔹 Doctor Dashboard — shows all upcoming appointments
@app.route('/doctor_dashboard/<int:user_id>')
def doctor_dashboard(user_id):
    user = User.query.get_or_404(user_id)
    doctor = Doctor.query.filter_by(name=user.name).first()
    if not doctor:
        return "❌ Doctor profile not found!"

    appointments = (
        db.session.query(Appointment, User, Hospital)
        .join(User, Appointment.patient_id == User.id)
        .join(Hospital, Appointment.hospital_id == Hospital.id)
        .filter(Appointment.doctor_id == doctor.id)
        .all()
    )

    return render_template("doctor_dashboard.html", doctor=doctor, appointments=appointments)

# 🔹 Update appointment status (Confirm / Cancel) — AJAX-enabled
@app.route('/update_appointment_status/<int:appointment_id>/<string:status>', methods=['POST'])
def update_appointment_status(appointment_id, status):
    appointment = Appointment.query.get_or_404(appointment_id)
    appointment.status = status
    db.session.commit()
    return jsonify({
        "success": True,
        "appointment_id": appointment.id,
        "status": appointment.status
    })

# 🔹 Book Appointment
@app.route('/book_appointment/<int:patient_id>', methods=['POST'])
def book_appointment(patient_id):
    hospital_id = request.form['hospital_id']
    doctor_id = request.form['doctor_id']
    date = request.form['date']
    time = request.form['time']

    new_appointment = Appointment(
        patient_id=patient_id,
        doctor_id=doctor_id,
        hospital_id=hospital_id,
        date=date,
        time=time,
        status="Pending"
    )
    db.session.add(new_appointment)
    db.session.commit()
    return f"✅ Appointment booked with Doctor {doctor_id} at Hospital {hospital_id} on {date} {time}"
# 🔹gallery
@app.route('/gallery')
def gallery():
    return render_template('gallery.html')


# 🔹 Book Appointment directly from doctor list page
@app.route('/book_appointment_from_doctor/<int:patient_id>/<int:doctor_id>/<int:hospital_id>', methods=['POST'])
def book_appointment_from_doctor(patient_id, doctor_id, hospital_id):
    date = request.form['date']
    time = request.form['time']

    doctor = Doctor.query.get_or_404(doctor_id)

    new_appointment = Appointment(
        patient_id=patient_id,
        doctor_id=doctor.id,
        hospital_id=hospital_id,
        date=date,
        time=time,
        status="Pending"
    )
    db.session.add(new_appointment)
    db.session.commit()

    return f"✅ Appointment booked successfully with Dr. {doctor.name} at {doctor.hospital.name} on {date} at {time}"

# ================= RUN APP ================= #
if __name__ == "__main__":
    app.run(debug=True)
