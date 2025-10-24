from app import db, User, app

with app.app_context():
    # ✅ Create test patient
    if not User.query.filter_by(email="test@patient.com").first():
        test_patient = User(
            name="Test Patient",
            email="test@patient.com",
            password="12345",
            role="patient"
        )
        db.session.add(test_patient)
        db.session.commit()
        print("✅ Test Patient created")
    else:
        print("⚠️ Test Patient already exists")

    # ✅ Create test doctor
    if not User.query.filter_by(email="test@doctor.com").first():
        test_doctor = User(
            name="Test Doctor",
            email="test@doctor.com",
            password="12345",
            role="doctor"
        )
        db.session.add(test_doctor)
        db.session.commit()
        print("✅ Test Doctor created")
    else:
        print("⚠️ Test Doctor already exists")
