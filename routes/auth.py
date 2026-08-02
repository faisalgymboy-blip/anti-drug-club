# =====================================================
# ANTI DRUG CLUB MANAGEMENT SYSTEM
# AUTH ROUTES
# =====================================================


# =====================================================
# FLASK IMPORTS
# =====================================================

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


# =====================================================
# SECURITY IMPORTS
# =====================================================

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# =====================================================
# FILE UPLOAD
# =====================================================

from werkzeug.utils import secure_filename


# =====================================================
# DATABASE
# =====================================================

from models.database import get_connection


# =====================================================
# PYTHON IMPORTS
# =====================================================

import os
import uuid
import io


# =====================================================
# QR CODE
# =====================================================

import qrcode


# =====================================================
# PDF
# =====================================================

from reportlab.lib.utils import ImageReader

from reportlab.pdfgen import canvas


# =====================================================
# BLUEPRINT
# =====================================================

auth = Blueprint(
    "auth",
    __name__
)


# =====================================================
# PROFILE IMAGE SETTINGS
# =====================================================

UPLOAD_FOLDER = os.path.join(
    "static",
    "uploads",
    "profile"
)


ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg"
}


os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# =====================================================
# CHECK ALLOWED IMAGE
# =====================================================

def allowed_file(filename):

    return (

        "." in filename

        and

        filename.rsplit(
            ".",
            1
        )[1].lower()

        in ALLOWED_EXTENSIONS

    )


# =====================================================
# STUDENT ID CARD SETTINGS
# =====================================================

ID_CARD_FOLDER = os.path.join(
    "static",
    "idcards"
)


os.makedirs(
    ID_CARD_FOLDER,
    exist_ok=True
)


# =====================================================
# REGISTER
# =====================================================

@auth.route(
    "/register",
    methods=[
        "GET",
        "POST"
    ]
)
def register():


    # =================================================
    # ALREADY LOGGED IN
    # =================================================

    if "user_id" in session:

        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # FORM SUBMISSION
    # =================================================

    if request.method == "POST":


        # =============================================
        # GET FORM DATA
        # =============================================

        fullname = request.form.get(
            "fullname",
            ""
        ).strip()


        register_no = request.form.get(
            "register_no",
            ""
        ).strip()


        department = request.form.get(
            "department",
            ""
        ).strip()


        year = request.form.get(
            "year",
            ""
        ).strip()


        phone = request.form.get(
            "phone",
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


        # =============================================
        # EMPTY FIELD VALIDATION
        # =============================================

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

            flash(
                "Please fill all fields.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.register"
                )
            )


        # =============================================
        # PASSWORD MATCH
        # =============================================

        if password != confirm_password:

            flash(
                "Passwords do not match!",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.register"
                )
            )


        # =============================================
        # PASSWORD LENGTH
        # =============================================

        if len(password) < 8:

            flash(
                "Password must be at least 8 characters.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.register"
                )
            )


        # =============================================
        # DATABASE CONNECTION
        # =============================================

        conn = get_connection()

        cursor = conn.cursor()


        try:


            # =========================================
            # CHECK EMAIL
            # =========================================

            cursor.execute("""

                SELECT id

                FROM members

                WHERE email=?

            """, (

                email,

            ))


            existing_email = cursor.fetchone()


            if existing_email:

                flash(
                    "Email already exists!",
                    "danger"
                )

                return redirect(
                    url_for(
                        "auth.register"
                    )
                )


            # =========================================
            # CHECK REGISTER NUMBER
            # =========================================

            cursor.execute("""

                SELECT id

                FROM members

                WHERE register_no=?

            """, (

                register_no,

            ))


            existing_register_no = (
                cursor.fetchone()
            )


            if existing_register_no:

                flash(
                    "Register Number already exists!",
                    "danger"
                )

                return redirect(
                    url_for(
                        "auth.register"
                    )
                )


            # =========================================
            # HASH PASSWORD
            # =========================================

            hashed_password = (
                generate_password_hash(
                    password
                )
            )


            # =========================================
            # INSERT STUDENT
            # =========================================

            cursor.execute("""

                INSERT INTO members
                (
                    fullname,
                    register_no,
                    department,
                    year,
                    phone,
                    email,
                    password,
                    role,
                    status
                )

                VALUES
                (?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (

                fullname,

                register_no,

                department,

                year,

                phone,

                email,

                hashed_password,

                "student",

                "active"

            ))


            # =========================================
            # SAVE
            # =========================================

            conn.commit()


            # =========================================
            # SUCCESS
            # =========================================

            flash(
                "Registration Successful! Please Login.",
                "success"
            )


            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ERROR
        # =============================================

        except Exception as error:


            conn.rollback()


            print(
                "Registration Error:",
                error
            )


            flash(
                "Registration failed. Please try again.",
                "danger"
            )


            return redirect(
                url_for(
                    "auth.register"
                )
            )


        # =============================================
        # CLOSE DATABASE
        # =============================================

        finally:

            conn.close()


    # =================================================
    # GET REGISTER PAGE
    # =================================================

    return render_template(
        "register.html"
    )
# =====================================================
# LOGIN
# =====================================================

@auth.route(
    "/login",
    methods=[
        "GET",
        "POST"
    ]
)
def login():


    # =================================================
    # ALREADY LOGGED IN
    # =================================================

    if "user_id" in session:

        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # LOGIN FORM SUBMISSION
    # =================================================

    if request.method == "POST":


        # =============================================
        # GET EMAIL
        # =============================================

        email = request.form.get(
            "email",
            ""
        ).strip().lower()


        # =============================================
        # GET PASSWORD
        # =============================================

        password = request.form.get(
            "password",
            ""
        )


        # =============================================
        # BASIC VALIDATION
        # =============================================

        if not email or not password:

            flash(
                "Please enter your email and password.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # DATABASE CONNECTION
        # =============================================

        conn = get_connection()

        cursor = conn.cursor()


        # =============================================
        # FIND USER
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE email=?

        """, (

            email,

        ))


        user = cursor.fetchone()


        conn.close()


        # =============================================
        # USER NOT FOUND
        # =============================================

        if not user:

            flash(
                "Invalid Email or Password!",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # PREVENT ADMIN LOGIN
        # =============================================

        if user["role"] != "student":

            flash(
                "Please login through the Admin Portal.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS CHECK
        # =============================================

        if user["status"] != "active":

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # PASSWORD CHECK
        # =============================================

        if not check_password_hash(
            user["password"],
            password
        ):

            flash(
                "Invalid Email or Password!",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # CREATE LOGIN SESSION
        # =============================================

        session["user_id"] = (
            user["id"]
        )


        session["fullname"] = (
            user["fullname"]
        )


        session["email"] = (
            user["email"]
        )


        session["role"] = (
            user["role"]
        )


        # =============================================
        # LOGIN SUCCESS
        # =============================================

        flash(
            "Login Successful!",
            "success"
        )


        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # SHOW LOGIN PAGE
    # =================================================

    return render_template(
        "login.html"
    )


# =====================================================
# FORGOT PASSWORD
# =====================================================

@auth.route(
    "/forgot-password",
    methods=[
        "GET",
        "POST"
    ]
)
def forgot_password():


    # =================================================
    # FORM SUBMISSION
    # =================================================

    if request.method == "POST":


        # =============================================
        # GET REGISTER NUMBER
        # =============================================

        register_no = request.form.get(
            "register_no",
            ""
        ).strip()


        # =============================================
        # GET EMAIL
        # =============================================

        email = request.form.get(
            "email",
            ""
        ).strip().lower()


        # =============================================
        # GET NEW PASSWORD
        # =============================================

        password = request.form.get(
            "password",
            ""
        )


        # =============================================
        # GET CONFIRM PASSWORD
        # =============================================

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )


        # =============================================
        # EMPTY FIELD VALIDATION
        # =============================================

        if not all([

            register_no,
            email,
            password,
            confirm_password

        ]):

            flash(
                "Please fill all fields.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.forgot_password"
                )
            )


        # =============================================
        # PASSWORD MATCH
        # =============================================

        if password != confirm_password:

            flash(
                "Passwords do not match!",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.forgot_password"
                )
            )


        # =============================================
        # PASSWORD LENGTH
        # =============================================

        if len(password) < 8:

            flash(
                "Password must be at least 8 characters.",
                "warning"
            )

            return redirect(
                url_for(
                    "auth.forgot_password"
                )
            )


        # =============================================
        # DATABASE CONNECTION
        # =============================================

        conn = get_connection()

        cursor = conn.cursor()


        try:


            # =========================================
            # FIND STUDENT
            # =========================================

            cursor.execute("""

                SELECT *

                FROM members

                WHERE register_no=?

                AND email=?

                AND role='student'

            """, (

                register_no,
                email

            ))


            user = cursor.fetchone()


            # =========================================
            # STUDENT NOT FOUND
            # =========================================

            if not user:

                flash(
                    "Register Number or Email is incorrect.",
                    "danger"
                )

                return redirect(
                    url_for(
                        "auth.forgot_password"
                    )
                )


            # =========================================
            # PREVENT SAME PASSWORD
            # =========================================

            if check_password_hash(
                user["password"],
                password
            ):

                flash(
                    "New password cannot be the same as the current password.",
                    "warning"
                )

                return redirect(
                    url_for(
                        "auth.forgot_password"
                    )
                )


            # =========================================
            # HASH NEW PASSWORD
            # =========================================

            hashed_password = (
                generate_password_hash(
                    password
                )
            )


            # =========================================
            # UPDATE PASSWORD
            # =========================================

            cursor.execute("""

                UPDATE members

                SET password=?

                WHERE id=?

            """, (

                hashed_password,

                user["id"]

            ))


            # =========================================
            # SAVE DATABASE
            # =========================================

            conn.commit()


            # =========================================
            # SUCCESS
            # =========================================

            flash(
                "Password reset successfully. Please login.",
                "success"
            )


            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # DATABASE ERROR
        # =============================================

        except Exception as error:


            conn.rollback()


            print(
                "Forgot Password Error:",
                error
            )


            flash(
                "Unable to reset password. Please try again.",
                "danger"
            )


            return redirect(
                url_for(
                    "auth.forgot_password"
                )
            )


        # =============================================
        # CLOSE CONNECTION
        # =============================================

        finally:

            conn.close()


    # =================================================
    # SHOW FORGOT PASSWORD PAGE
    # =================================================

    return render_template(
        "forgot_password.html"
    )

# =====================================================
# DASHBOARD
# =====================================================

@auth.route("/dashboard")
def dashboard():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


        # =============================================
        # STUDENT NOT FOUND
        # =============================================

        if not user:

            session.clear()

            flash(
                "Student account not found. Please login again.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS CHECK
        # =============================================

        if user["status"] != "active":

            session.clear()

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =================================================
        # TOTAL STUDENT MEMBERS
        # =================================================

        cursor.execute("""

            SELECT COUNT(*)

            FROM members

            WHERE role='student'

        """)


        members = cursor.fetchone()[0]


        # =================================================
        # TOTAL EVENTS
        # =================================================

        cursor.execute("""

            SELECT COUNT(*)

            FROM events

        """)


        events = cursor.fetchone()[0]


        # =================================================
        # TOTAL GALLERY IMAGES
        # =================================================

        cursor.execute("""

            SELECT COUNT(*)

            FROM gallery

        """)


        gallery = cursor.fetchone()[0]


        # =================================================
        # TOTAL ANNOUNCEMENTS
        # =================================================

        cursor.execute("""

            SELECT COUNT(*)

            FROM announcements

        """)


        announcements = cursor.fetchone()[0]


        # =================================================
        # STUDENT ATTENDANCE TOTAL
        # =================================================
        #
        # This counts attendance records belonging
        # only to the logged-in student.
        #
        # It does NOT count every club event.
        # =================================================

        cursor.execute("""

            SELECT COUNT(*)

            FROM attendance

            WHERE member_id=?

        """, (

            session["user_id"],

        ))


        attendance_total = (
            cursor.fetchone()[0]
        )


        # =================================================
        # PRESENT COUNT
        # =================================================

        cursor.execute("""

            SELECT COUNT(*)

            FROM attendance

            WHERE member_id=?

            AND LOWER(status)='present'

        """, (

            session["user_id"],

        ))


        attendance_present = (
            cursor.fetchone()[0]
        )


        # =================================================
        # ABSENT COUNT
        # =================================================

        cursor.execute("""

            SELECT COUNT(*)

            FROM attendance

            WHERE member_id=?

            AND LOWER(status)='absent'

        """, (

            session["user_id"],

        ))


        attendance_absent = (
            cursor.fetchone()[0]
        )


        # =================================================
        # ATTENDANCE PERCENTAGE
        # =================================================

        if attendance_total > 0:

            attendance_percentage = round(

                (
                    attendance_present
                    /
                    attendance_total
                )
                * 100,

                1

            )

        else:

            attendance_percentage = 0


        # =================================================
        # RECENT STUDENT ATTENDANCE
        # =================================================
        #
        # Show the latest 5 attendance records.
        #
        # Event details are joined so dashboard.html
        # can display:
        #
        # Event
        # Date
        # Location
        # Status
        #
        # =================================================

        cursor.execute("""

            SELECT

                attendance.id,

                attendance.status,

                attendance.marked_at,

                events.id
                    AS event_id,

                events.title
                    AS event_title,

                events.event_date,

                events.location

            FROM attendance

            INNER JOIN events

                ON attendance.event_id
                =
                events.id

            WHERE attendance.member_id=?

            ORDER BY

                events.event_date DESC,

                attendance.marked_at DESC

            LIMIT 5

        """, (

            session["user_id"],

        ))


        recent_attendance = (
            cursor.fetchall()
        )


        # =================================================
        # UPCOMING EVENTS
        # =================================================
        #
        # event_date is stored in YYYY-MM-DD format,
        # so SQLite date('now') can compare it.
        # =================================================

        cursor.execute("""

            SELECT *

            FROM events

            WHERE event_date IS NOT NULL

            AND event_date != ''

            AND event_date >= date('now')

            ORDER BY event_date ASC

            LIMIT 3

        """)


        upcoming_events = (
            cursor.fetchall()
        )


        # =================================================
        # LATEST ANNOUNCEMENTS
        # =================================================

        cursor.execute("""

            SELECT *

            FROM announcements

            ORDER BY created_at DESC

            LIMIT 3

        """)


        latest_announcements = (
            cursor.fetchall()
        )


        # =================================================
        # UPDATE SESSION INFORMATION
        # =================================================
        #
        # This keeps the session name/email synchronized
        # with the current database values.
        # =================================================

        session["fullname"] = (
            user["fullname"]
        )


        session["email"] = (
            user["email"]
        )


        # =================================================
        # RENDER STUDENT DASHBOARD
        # =================================================

        return render_template(

            "dashboard.html",


            # =========================================
            # STUDENT INFORMATION
            # =========================================

            fullname=user["fullname"],

            user=user,


            # =========================================
            # EXISTING DASHBOARD COUNTS
            # =========================================

            members=members,

            events=events,

            gallery=gallery,

            announcements=announcements,


            # =========================================
            # STUDENT ATTENDANCE
            # =========================================

            attendance_total=
            attendance_total,

            attendance_present=
            attendance_present,

            attendance_absent=
            attendance_absent,

            attendance_percentage=
            attendance_percentage,

            recent_attendance=
            recent_attendance,


            # =========================================
            # DASHBOARD CONTENT
            # =========================================

            upcoming_events=
            upcoming_events,

            latest_announcements=
            latest_announcements

        )


    # =================================================
    # DASHBOARD ERROR
    # =================================================

    except Exception as error:

        print(
            "Dashboard Error:",
            error
        )


        flash(
            "Unable to load dashboard. Please try again.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()

# =====================================================
# STUDENT EVENTS
# =====================================================

@auth.route("/events")
def events():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


        # =============================================
        # STUDENT NOT FOUND
        # =============================================

        if not user:

            session.clear()

            flash(
                "Student account not found. Please login again.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS CHECK
        # =============================================

        if user["status"] != "active":

            session.clear()

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # GET EVENTS
        # =============================================

        cursor.execute("""

            SELECT *

            FROM events

            ORDER BY

                event_date DESC,

                created_at DESC

        """)


        event_list = cursor.fetchall()


        # =============================================
        # RENDER EVENTS PAGE
        # =============================================

        return render_template(

            "student_events.html",

            fullname=user["fullname"],

            user=user,

            events=event_list

        )


    # =================================================
    # ERROR
    # =================================================

    except Exception as error:

        print(
            "Student Events Error:",
            error
        )


        flash(
            "Unable to load events. Please try again.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()


# =====================================================
# STUDENT GALLERY
# =====================================================

@auth.route("/gallery")
def gallery():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


        # =============================================
        # STUDENT NOT FOUND
        # =============================================

        if not user:

            session.clear()

            flash(
                "Student account not found. Please login again.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS CHECK
        # =============================================

        if user["status"] != "active":

            session.clear()

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # GET GALLERY IMAGES
        # =============================================

        cursor.execute("""

            SELECT *

            FROM gallery

            ORDER BY uploaded_at DESC

        """)


        images = cursor.fetchall()


        # =============================================
        # RENDER GALLERY
        # =============================================

        return render_template(

            "student_gallery.html",

            fullname=user["fullname"],

            user=user,

            images=images

        )


    # =================================================
    # ERROR
    # =================================================

    except Exception as error:

        print(
            "Student Gallery Error:",
            error
        )


        flash(
            "Unable to load gallery. Please try again.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()


# =====================================================
# STUDENT ANNOUNCEMENTS
# =====================================================

@auth.route("/announcements")
def announcements():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


        # =============================================
        # STUDENT NOT FOUND
        # =============================================

        if not user:

            session.clear()

            flash(
                "Student account not found. Please login again.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS CHECK
        # =============================================

        if user["status"] != "active":

            session.clear()

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # GET ANNOUNCEMENTS
        # =============================================

        cursor.execute("""

            SELECT *

            FROM announcements

            ORDER BY created_at DESC

        """)


        announcement_list = (
            cursor.fetchall()
        )


        # =============================================
        # RENDER ANNOUNCEMENTS
        # =============================================

        return render_template(

            "student_announcements.html",

            fullname=user["fullname"],

            user=user,

            announcements=announcement_list

        )


    # =================================================
    # ERROR
    # =================================================

    except Exception as error:

        print(
            "Student Announcements Error:",
            error
        )


        flash(
            "Unable to load announcements. Please try again.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()

# =====================================================
# STUDENT PROFILE
# =====================================================

@auth.route(
    "/profile",
    methods=[
        "GET",
        "POST"
    ]
)
def profile():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


        # =============================================
        # STUDENT NOT FOUND
        # =============================================

        if not user:

            session.clear()

            flash(
                "Student account not found. Please login again.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS CHECK
        # =============================================

        if user["status"] != "active":

            session.clear()

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =================================================
        # UPDATE PROFILE
        # =================================================

        if request.method == "POST":


            # =========================================
            # GET FORM DATA
            # =========================================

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


            # =========================================
            # BASIC VALIDATION
            # =========================================

            if not all([

                fullname,
                email,
                phone

            ]):

                flash(
                    "Name, email and phone are required.",
                    "danger"
                )

                return redirect(
                    url_for(
                        "auth.profile"
                    )
                )


            # =========================================
            # CURRENT PROFILE IMAGE
            # =========================================

            profile_image = (
                user["profile_image"]
                or
                "default.png"
            )


            # =========================================
            # CHECK EMAIL ALREADY EXISTS
            # =========================================

            cursor.execute("""

                SELECT id

                FROM members

                WHERE email=?

                AND id!=?

            """, (

                email,

                session["user_id"]

            ))


            existing_email = (
                cursor.fetchone()
            )


            if existing_email:

                flash(
                    "Email already exists.",
                    "danger"
                )

                return redirect(
                    url_for(
                        "auth.profile"
                    )
                )


            # =========================================
            # PROFILE IMAGE UPLOAD
            # =========================================

            file = request.files.get(
                "profile_image"
            )


            if (
                file
                and
                file.filename
            ):


                # =====================================
                # CHECK FILE TYPE
                # =====================================

                if not allowed_file(
                    file.filename
                ):

                    flash(
                        "Only JPG, JPEG and PNG images are allowed.",
                        "danger"
                    )

                    return redirect(
                        url_for(
                            "auth.profile"
                        )
                    )


                # =====================================
                # SECURE ORIGINAL FILENAME
                # =====================================

                safe_filename = (
                    secure_filename(
                        file.filename
                    )
                )


                # =====================================
                # GET EXTENSION
                # =====================================

                extension = (
                    safe_filename
                    .rsplit(
                        ".",
                        1
                    )[1]
                    .lower()
                )


                # =====================================
                # CREATE UNIQUE FILENAME
                # =====================================

                new_filename = (

                    str(
                        uuid.uuid4()
                    )

                    + "."

                    + extension

                )


                # =====================================
                # NEW IMAGE PATH
                # =====================================

                new_image_path = os.path.join(

                    UPLOAD_FOLDER,

                    new_filename

                )


                # =====================================
                # SAVE NEW PROFILE IMAGE
                # =====================================

                file.save(
                    new_image_path
                )


                # =====================================
                # DELETE OLD PROFILE IMAGE
                # =====================================

                if (
                    profile_image
                    !=
                    "default.png"
                ):


                    old_image_path = os.path.join(

                        UPLOAD_FOLDER,

                        profile_image

                    )


                    if os.path.isfile(
                        old_image_path
                    ):

                        try:

                            os.remove(
                                old_image_path
                            )

                        except OSError as error:

                            print(
                                "Old Profile Image Delete Error:",
                                error
                            )


                # =====================================
                # SET NEW IMAGE
                # =====================================

                profile_image = (
                    new_filename
                )


            # =========================================
            # UPDATE STUDENT PROFILE
            # =========================================

            cursor.execute("""

                UPDATE members

                SET

                    fullname=?,

                    email=?,

                    phone=?,

                    profile_image=?

                WHERE id=?

                AND role='student'

            """, (

                fullname,

                email,

                phone,

                profile_image,

                session["user_id"]

            ))


            # =========================================
            # SAVE DATABASE
            # =========================================

            conn.commit()


            # =========================================
            # UPDATE SESSION
            # =========================================

            session["fullname"] = (
                fullname
            )


            session["email"] = (
                email
            )


            # =========================================
            # SUCCESS
            # =========================================

            flash(
                "Profile updated successfully!",
                "success"
            )


            return redirect(
                url_for(
                    "auth.profile"
                )
            )


        # =================================================
        # SHOW PROFILE PAGE
        # =================================================

        return render_template(

            "student_profile.html",

            fullname=user["fullname"],

            user=user

        )


    # =================================================
    # PROFILE ERROR
    # =================================================

    except Exception as error:


        conn.rollback()


        print(
            "Student Profile Error:",
            error
        )


        flash(
            "Unable to update profile. Please try again.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()


# =====================================================
# CHANGE STUDENT PASSWORD
# =====================================================

@auth.route(
    "/change-password",
    methods=[
        "POST"
    ]
)
def change_password():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # GET PASSWORD DATA
    # =================================================

    current_password = request.form.get(
        "current_password",
        ""
    )


    new_password = request.form.get(
        "new_password",
        ""
    )


    confirm_password = request.form.get(
        "confirm_password",
        ""
    )


    # =================================================
    # EMPTY FIELD VALIDATION
    # =================================================

    if not all([

        current_password,
        new_password,
        confirm_password

    ]):

        flash(
            "Please fill all password fields.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.profile"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


        # =============================================
        # STUDENT NOT FOUND
        # =============================================

        if not user:

            session.clear()

            flash(
                "Student account not found. Please login again.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS
        # =============================================

        if user["status"] != "active":

            session.clear()

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # VERIFY CURRENT PASSWORD
        # =============================================

        if not check_password_hash(

            user["password"],

            current_password

        ):

            flash(
                "Current password is incorrect.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.profile"
                )
            )


        # =============================================
        # NEW PASSWORD MATCH
        # =============================================

        if (
            new_password
            !=
            confirm_password
        ):

            flash(
                "New passwords do not match.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.profile"
                )
            )


        # =============================================
        # PASSWORD LENGTH
        # =============================================

        if len(
            new_password
        ) < 8:

            flash(
                "Password must be at least 8 characters.",
                "warning"
            )

            return redirect(
                url_for(
                    "auth.profile"
                )
            )


        # =============================================
        # PREVENT SAME PASSWORD
        # =============================================

        if check_password_hash(

            user["password"],

            new_password

        ):

            flash(
                "New password cannot be the same as the current password.",
                "warning"
            )

            return redirect(
                url_for(
                    "auth.profile"
                )
            )


        # =============================================
        # HASH NEW PASSWORD
        # =============================================

        hashed_password = (
            generate_password_hash(
                new_password
            )
        )


        # =============================================
        # UPDATE PASSWORD
        # =============================================

        cursor.execute("""

            UPDATE members

            SET password=?

            WHERE id=?

            AND role='student'

        """, (

            hashed_password,

            session["user_id"]

        ))


        # =============================================
        # SAVE
        # =============================================

        conn.commit()


        # =============================================
        # SUCCESS
        # =============================================

        flash(
            "Password changed successfully!",
            "success"
        )


        return redirect(
            url_for(
                "auth.profile"
            )
        )


    # =================================================
    # PASSWORD UPDATE ERROR
    # =================================================

    except Exception as error:


        conn.rollback()


        print(
            "Change Password Error:",
            error
        )


        flash(
            "Unable to change password. Please try again.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.profile"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()

# =====================================================
# STUDENT ID CARD
# =====================================================

@auth.route("/student-id")
def student_id():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


        # =============================================
        # STUDENT NOT FOUND
        # =============================================

        if not user:

            session.clear()

            flash(
                "Student not found. Please login again.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # ACCOUNT STATUS
        # =============================================

        if user["status"] != "active":

            session.clear()

            flash(
                "Your account has been deactivated.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.login"
                )
            )


        # =============================================
        # SHOW STUDENT ID PAGE
        # =============================================

        return render_template(

            "student_id.html",

            user=user,

            fullname=user["fullname"]

        )


    # =================================================
    # ERROR
    # =================================================

    except Exception as error:


        print(
            "Student ID Error:",
            error
        )


        flash(
            "Unable to load Student ID Card.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()


# =====================================================
# DOWNLOAD STUDENT ID PDF
# =====================================================

@auth.route("/student-id/download")
def download_student_id():


    # =================================================
    # CHECK LOGIN
    # =================================================

    if "user_id" not in session:

        flash(
            "Please login first.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # DATABASE CONNECTION
    # =================================================

    conn = get_connection()

    cursor = conn.cursor()


    try:


        # =============================================
        # GET LOGGED-IN STUDENT
        # =============================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE id=?

            AND role='student'

        """, (

            session["user_id"],

        ))


        user = cursor.fetchone()


    # =================================================
    # DATABASE ERROR
    # =================================================

    except Exception as error:


        print(
            "Student ID PDF Database Error:",
            error
        )


        flash(
            "Unable to load student information.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.dashboard"
            )
        )


    # =================================================
    # CLOSE DATABASE
    # =================================================

    finally:

        conn.close()


    # =================================================
    # STUDENT NOT FOUND
    # =================================================

    if not user:

        session.clear()

        flash(
            "Student not found. Please login again.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    # =================================================
    # ACCOUNT STATUS
    # =================================================

    if user["status"] != "active":

        session.clear()

        flash(
            "Your account has been deactivated.",
            "danger"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )


    try:


        # =================================================
        # CREATE QR CODE CONTENT
        # =================================================

        qr_text = (

            f"ANTI DRUG CLUB\n"

            f"Name: {user['fullname']}\n"

            f"Register No: {user['register_no']}\n"

            f"Department: {user['department']}\n"

            f"Year: {user['year']}\n"

            f"Role: Student Member"

        )


        # =================================================
        # CREATE QR CODE
        # =================================================

        qr = qrcode.make(
            qr_text
        )


        qr_buffer = io.BytesIO()


        qr.save(
            qr_buffer,
            format="PNG"
        )


        qr_buffer.seek(0)


        # =================================================
        # CREATE PDF BUFFER
        # =================================================

        pdf = io.BytesIO()


        c = canvas.Canvas(
            pdf
        )


        c.setTitle(
            "Student ID Card"
        )


        # =================================================
        # PDF HEADER
        # =================================================

        c.setFont(
            "Helvetica-Bold",
            20
        )


        c.drawCentredString(

            300,

            790,

            "ANTI DRUG CLUB"

        )


        c.setFont(
            "Helvetica",
            13
        )


        c.drawCentredString(

            300,

            770,

            "Student Membership Card"

        )


        c.line(

            50,

            750,

            550,

            750

        )


        # =================================================
        # STUDENT PROFILE IMAGE
        # =================================================

        profile_image = (

            user["profile_image"]

            or

            "default.png"

        )


        image_path = os.path.join(

            UPLOAD_FOLDER,

            profile_image

        )


        # =================================================
        # FALLBACK TO DEFAULT IMAGE
        # =================================================

        if not os.path.isfile(
            image_path
        ):

            image_path = os.path.join(

                UPLOAD_FOLDER,

                "default.png"

            )


        # =================================================
        # DRAW PROFILE IMAGE
        # =================================================

        if os.path.isfile(
            image_path
        ):

            try:

                c.drawImage(

                    image_path,

                    60,

                    560,

                    width=110,

                    height=110,

                    preserveAspectRatio=True,

                    mask="auto"

                )

            except Exception as image_error:

                print(
                    "Student ID Image Error:",
                    image_error
                )


        # =================================================
        # STUDENT DETAILS
        # =================================================

        c.setFont(
            "Helvetica-Bold",
            13
        )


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


        # =================================================
        # QR CODE
        # =================================================

        qr_image = ImageReader(
            qr_buffer
        )


        c.drawImage(

            qr_image,

            390,

            510,

            width=120,

            height=120,

            preserveAspectRatio=True,

            mask="auto"

        )


        c.setFont(
            "Helvetica",
            10
        )


        c.drawString(

            385,

            495,

            "Scan Student Information"

        )


        # =================================================
        # DIVIDER
        # =================================================

        c.line(

            50,

            470,

            550,

            470

        )


        # =================================================
        # FOOTER MESSAGE
        # =================================================

        c.setFont(
            "Helvetica",
            11
        )


        c.drawCentredString(

            300,

            445,

            "Together Towards A Drug-Free Campus"

        )


        # =================================================
        # STUDENT STATUS
        # =================================================

        c.setFont(
            "Helvetica-Bold",
            10
        )


        c.drawCentredString(

            300,

            425,

            "ACTIVE STUDENT MEMBER"

        )


        # =================================================
        # SAVE PDF
        # =================================================

        c.save()


        pdf.seek(0)


        # =================================================
        # SAFE DOWNLOAD FILE NAME
        # =================================================

        register_no = str(
            user["register_no"]
        )


        safe_register_no = "".join(

            character

            for character in register_no

            if (
                character.isalnum()
                or
                character in (
                    "-",
                    "_"
                )
            )

        )


        if not safe_register_no:

            safe_register_no = (
                "Student"
            )


        download_name = (

            "ADC_Student_ID_"

            + safe_register_no

            + ".pdf"

        )


        # =================================================
        # SEND PDF
        # =================================================

        return send_file(

            pdf,

            as_attachment=True,

            download_name=download_name,

            mimetype="application/pdf"

        )


    # =================================================
    # PDF GENERATION ERROR
    # =================================================

    except Exception as error:


        print(
            "Student ID PDF Error:",
            error
        )


        flash(
            "Unable to generate Student ID PDF.",
            "danger"
        )


        return redirect(
            url_for(
                "auth.student_id"
            )
        )
    
# =====================================================
# LOGOUT
# =====================================================

@auth.route("/logout")
def logout():


    # =================================================
    # CLEAR STUDENT SESSION
    # =================================================

    session.clear()


    # =================================================
    # SUCCESS MESSAGE
    # =================================================

    flash(
        "You have been logged out successfully.",
        "success"
    )


    # =================================================
    # RETURN TO LOGIN PAGE
    # =================================================

    return redirect(
        url_for(
            "auth.login"
        )
    )


# =====================================================
# END OF AUTH ROUTES
# =====================================================