from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    send_file
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.utils import secure_filename

from models.database import get_connection

import os
import uuid
import io

import qrcode

from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

# =====================================
# Blueprint
# =====================================

auth = Blueprint("auth", __name__)

# =====================================
# PROFILE IMAGE SETTINGS
# =====================================

UPLOAD_FOLDER = "static/uploads/profile"

ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg"
}

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


def allowed_file(filename):

    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

# =====================================
# ID CARD SETTINGS
# =====================================

ID_CARD_FOLDER = "static/idcards"

os.makedirs(
    ID_CARD_FOLDER,
    exist_ok=True
)


# =====================================
# REGISTER
# =====================================

@auth.route("/register", methods=["GET", "POST"])
def register():

    # If already logged in
    if "user_id" in session:
        return redirect(url_for("auth.dashboard"))

    # Handle Form Submission
    if request.method == "POST":

        fullname = request.form.get("fullname", "").strip()
        register_no = request.form.get("register_no", "").strip()
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # ==========================
        # Basic Validation
        # ==========================

        if not all([
            fullname,
            register_no,
            department,
            year,
            phone,
            email,
            password,
            confirm_password
        ]):
            flash("Please fill all fields.", "danger")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "danger")
            return redirect(url_for("auth.register"))

        conn = get_connection()
        cursor = conn.cursor()

        try:

            # ==========================
            # Email Check
            # ==========================

            cursor.execute(
                "SELECT id FROM members WHERE email=?",
                (email,)
            )

            if cursor.fetchone():
                flash("Email already exists!", "danger")
                return redirect(url_for("auth.register"))

            # ==========================
            # Register Number Check
            # ==========================

            cursor.execute(
                "SELECT id FROM members WHERE register_no=?",
                (register_no,)
            )

            if cursor.fetchone():
                flash("Register Number already exists!", "danger")
                return redirect(url_for("auth.register"))

            # ==========================
            # Password Hash
            # ==========================

            hashed_password = generate_password_hash(password)

            # ==========================
            # Insert User
            # ==========================

            cursor.execute("""

                INSERT INTO members
                (
                    fullname,
                    register_no,
                    department,
                    year,
                    phone,
                    email,
                    password
                )

                VALUES
                (?, ?, ?, ?, ?, ?, ?)

            """, (

                fullname,
                register_no,
                department,
                year,
                phone,
                email,
                hashed_password

            ))

            conn.commit()

            flash(
                "Registration Successful! Please Login.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except Exception as e:

            conn.rollback()

            flash(
                f"Registration Failed: {e}",
                "danger"
            )

            return redirect(url_for("auth.register"))

        finally:

            conn.close()

    # ==========================
    # GET Request
    # ==========================

    return render_template("register.html")

# =====================================
# LOGIN
# =====================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:

        return redirect(
            url_for("auth.dashboard")
        )

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(

            "SELECT * FROM members WHERE email=?",

            (email,)

        )

        user = cursor.fetchone()

        conn.close()

        if not user:

            flash(
                "Invalid Email or Password!",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

        if user["role"] != "student":

            flash(
                "Please login through the Admin Portal.",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

        if user["status"] != "active":

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

        if not check_password_hash(
            user["password"],
            password
        ):

            flash(
                "Invalid Email or Password!",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

        session["user_id"] = user["id"]
        session["fullname"] = user["fullname"]
        session["email"] = user["email"]
        session["role"] = user["role"]

        flash(
            "Login Successful!",
            "success"
        )

        return redirect(
            url_for("auth.dashboard")
        )

    return render_template(
        "login.html"
    )


# =====================================
# FORGOT PASSWORD
# =====================================

@auth.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        register_no = request.form.get(
            "register_no",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )

        # Password Match

        if password != confirm_password:

            flash(
                "Passwords do not match!",
                "danger"
            )

            return redirect(
                url_for("auth.forgot_password")
            )

        # Password Length

        if len(password) < 8:

            flash(
                "Password must be at least 8 characters.",
                "warning"
            )

            return redirect(
                url_for("auth.forgot_password")
            )

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT *

            FROM members

            WHERE register_no=?
            AND email=?

        """, (

            register_no,
            email

        ))

        user = cursor.fetchone()

        if not user:

            conn.close()

            flash(
                "Register Number or Email is incorrect.",
                "danger"
            )

            return redirect(
                url_for("auth.forgot_password")
            )

        # Prevent Same Password

        if check_password_hash(
            user["password"],
            password
        ):

            conn.close()

            flash(
                "New password cannot be the same as the current password.",
                "warning"
            )

            return redirect(
                url_for("auth.forgot_password")
            )

        hashed_password = generate_password_hash(
            password
        )

        cursor.execute("""

            UPDATE members

            SET password=?

            WHERE id=?

        """, (

            hashed_password,
            user["id"]

        ))

        conn.commit()
        conn.close()

        flash(
            "Password reset successfully. Please login.",
            "success"
        )

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "forgot_password.html"
    )

# =====================================
# DASHBOARD
# =====================================

@auth.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    conn = get_connection()
    cursor = conn.cursor()

    # Logged-in Student

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    # Dashboard Counts

    cursor.execute(
        "SELECT COUNT(*) FROM members WHERE role='student'"
    )

    members = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM events"
    )

    events = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM gallery"
    )

    gallery = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM announcements"
    )

    announcements = cursor.fetchone()[0]

    conn.close()

    return render_template(

        "dashboard.html",

        fullname=user["fullname"],

        user=user,

        members=members,

        events=events,

        gallery=gallery,

        announcements=announcements

    )


# =====================================
# STUDENT EVENTS
# =====================================

@auth.route("/events")
def events():

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM events

        ORDER BY event_date DESC

    """)

    events = cursor.fetchall()

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    conn.close()

    return render_template(

        "student_events.html",

        fullname=user["fullname"],

        user=user,

        events=events

    )


# =====================================
# STUDENT GALLERY
# =====================================

@auth.route("/gallery")
def gallery():

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM gallery

        ORDER BY uploaded_at DESC

    """)

    images = cursor.fetchall()

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    conn.close()

    return render_template(

        "student_gallery.html",

        fullname=user["fullname"],

        user=user,

        images=images

    )


# =====================================
# STUDENT ANNOUNCEMENTS
# =====================================

@auth.route("/announcements")
def announcements():

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM announcements

        ORDER BY created_at DESC

    """)

    announcements = cursor.fetchall()

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    conn.close()

    return render_template(

        "student_announcements.html",

        fullname=user["fullname"],

        user=user,

        announcements=announcements

    )

# =====================================
# STUDENT PROFILE
# =====================================

@auth.route("/profile", methods=["GET", "POST"])
def profile():

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    if request.method == "POST":

        fullname = request.form.get(
            "fullname",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        profile_image = user["profile_image"]

        # =============================
        # Upload Profile Image
        # =============================

        file = request.files.get("profile_image")

        if file and file.filename != "":

            if allowed_file(file.filename):

                # Delete old image

                if (
                    profile_image != "default.png"
                    and os.path.exists(
                        os.path.join(
                            UPLOAD_FOLDER,
                            profile_image
                        )
                    )
                ):

                    os.remove(
                        os.path.join(
                            UPLOAD_FOLDER,
                            profile_image
                        )
                    )

                extension = secure_filename(
                    file.filename
                ).rsplit(".", 1)[1].lower()

                filename = (
                    str(uuid.uuid4())
                    + "."
                    + extension
                )

                file.save(

                    os.path.join(
                        UPLOAD_FOLDER,
                        filename
                    )

                )

                profile_image = filename

            else:

                conn.close()

                flash(
                    "Only JPG, JPEG and PNG images are allowed.",
                    "danger"
                )

                return redirect(
                    url_for("auth.profile")
                )

        # =============================
        # Check Email Already Exists
        # =============================

        cursor.execute("""

            SELECT id

            FROM members

            WHERE email=?
            AND id!=?

        """, (

            email,
            session["user_id"]

        ))

        if cursor.fetchone():

            conn.close()

            flash(
                "Email already exists.",
                "danger"
            )

            return redirect(
                url_for("auth.profile")
            )

        # =============================
        # Update Profile
        # =============================

        cursor.execute("""

            UPDATE members

            SET

                fullname=?,
                email=?,
                phone=?,
                profile_image=?

            WHERE id=?

        """, (

            fullname,
            email,
            phone,
            profile_image,
            session["user_id"]

        ))

        conn.commit()

        session["fullname"] = fullname
        session["email"] = email

        flash(
            "Profile updated successfully!",
            "success"
        )

        return redirect(
            url_for("auth.profile")
        )

    conn.close()

    return render_template(

        "student_profile.html",

        fullname=session["fullname"],

        user=user

    )

# =====================================
# CHANGE PASSWORD
# =====================================

@auth.route("/change-password", methods=["POST"])
def change_password():

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    current_password = request.form.get(
        "current_password",
        ""
    ).strip()

    new_password = request.form.get(
        "new_password",
        ""
    ).strip()

    confirm_password = request.form.get(
        "confirm_password",
        ""
    ).strip()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    if not user:

        conn.close()

        flash(
            "User not found.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    # -----------------------------
    # Verify Current Password
    # -----------------------------

    if not check_password_hash(
        user["password"],
        current_password
    ):

        conn.close()

        flash(
            "Current password is incorrect.",
            "danger"
        )

        return redirect(
            url_for("auth.profile")
        )

    # -----------------------------
    # Check Password Match
    # -----------------------------

    if new_password != confirm_password:

        conn.close()

        flash(
            "New passwords do not match.",
            "danger"
        )

        return redirect(
            url_for("auth.profile")
        )

    # -----------------------------
    # Password Length
    # -----------------------------

    if len(new_password) < 8:

        conn.close()

        flash(
            "Password must be at least 8 characters.",
            "warning"
        )

        return redirect(
            url_for("auth.profile")
        )

    # -----------------------------
    # Prevent Same Password
    # -----------------------------

    if check_password_hash(
        user["password"],
        new_password
    ):

        conn.close()

        flash(
            "New password cannot be the same as the current password.",
            "warning"
        )

        return redirect(
            url_for("auth.profile")
        )

    # -----------------------------
    # Update Password
    # -----------------------------

    hashed_password = generate_password_hash(
        new_password
    )

    cursor.execute("""

        UPDATE members

        SET password=?

        WHERE id=?

    """, (

        hashed_password,
        session["user_id"]

    ))

    conn.commit()
    conn.close()

    flash(
        "Password changed successfully!",
        "success"
    )

    return redirect(
        url_for("auth.profile")
    )

# =====================================
# STUDENT ID CARD
# =====================================

@auth.route("/student-id")
def student_id():

    # Check Login

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    conn = get_connection()
    cursor = conn.cursor()

    # Get Logged-in Student

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    conn.close()

    # User Not Found

    if not user:

        flash(
            "Student not found.",
            "danger"
        )

        return redirect(
            url_for("auth.dashboard")
        )

    # Open Student ID Page

    return render_template(

        "student_id.html",

        user=user,

        fullname=user["fullname"]

    )

# =====================================
# DOWNLOAD STUDENT ID PDF
# =====================================

@auth.route("/student-id/download")
def download_student_id():

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    conn.close()

    if not user:

        flash(
            "Student not found.",
            "danger"
        )

        return redirect(
            url_for("auth.dashboard")
        )

    # -------------------------
    # Create QR Code
    # -------------------------

    qr_text = f"""

Name: {user['fullname']}
Register No: {user['register_no']}
Department: {user['department']}
Year: {user['year']}

"""

    qr = qrcode.make(qr_text)

    qr_buffer = io.BytesIO()

    qr.save(qr_buffer)

    qr_buffer.seek(0)

    # -------------------------
    # Create PDF
    # -------------------------

    pdf = io.BytesIO()

    c = canvas.Canvas(pdf)

    c.setTitle("Student ID Card")

    c.setFont("Helvetica-Bold",20)

    c.drawString(
        170,
        790,
        "ANTI DRUG CLUB"
    )

    c.setFont("Helvetica",13)

    c.drawString(
        160,
        770,
        "Student Membership Card"
    )

    c.line(
        50,
        750,
        550,
        750
    )

    # -------------------------
    # Student Photo
    # -------------------------

    image_path = os.path.join(

        "static",
        "uploads",
        "profile",
        user["profile_image"]

    )

    if os.path.exists(image_path):

        c.drawImage(

            image_path,

            60,

            560,

            width=110,

            height=110

        )

    # -------------------------
    # Student Details
    # -------------------------

    c.setFont("Helvetica-Bold",13)

    c.drawString(
        200,
        670,
        f"Name : {user['fullname']}"
    )

    c.drawString(
        200,
        640,
        f"Register No : {user['register_no']}"
    )

    c.drawString(
        200,
        610,
        f"Department : {user['department']}"
    )

    c.drawString(
        200,
        580,
        f"Year : {user['year']}"
    )

    c.drawString(
        200,
        550,
        "Role : Student Member"
    )

    # -------------------------
    # QR Code
    # -------------------------

    qr_image = ImageReader(qr_buffer)

    c.drawImage(

        qr_image,

        390,

        510,

        width=120,

        height=120

    )

    c.setFont("Helvetica",10)

    c.drawString(
        385,
        495,
        "Scan Student Information"
    )

    # -------------------------
    # Footer
    # -------------------------

    c.line(
        50,
        470,
        550,
        470
    )

    c.setFont("Helvetica",11)

    c.drawCentredString(

        300,

        445,

        "Together Towards A Drug-Free Campus"

    )

    c.save()

    pdf.seek(0)

    return send_file(

        pdf,

        as_attachment=True,

        download_name="Student_ID_Card.pdf",

        mimetype="application/pdf"

    )



# =====================================
# LOGOUT
# =====================================

@auth.route("/logout")
def logout():

    session.clear()

    flash(
        "Logged Out Successfully!",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )
