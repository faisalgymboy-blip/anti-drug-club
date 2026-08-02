from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    current_app
)

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)
from werkzeug.utils import secure_filename
from functools import wraps

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from flask import send_file
from io import BytesIO

from models.database import get_connection

import os

# =====================================================
# Blueprint
# =====================================================

admin = Blueprint("admin", __name__)

# =====================================================
# Admin Login Required Decorator
# =====================================================

def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        if "admin_id" not in session:

            flash(
                "Please login through the Admin Portal.",
                "danger"
            )

            return redirect(
                url_for("admin.admin_login")
            )

        return func(*args, **kwargs)

    return wrapper


# =====================================================
# ADMIN LOGIN
# =====================================================

@admin.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if "admin_id" in session:
        return redirect(
            url_for("admin.admin_dashboard")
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

        cursor.execute("""
            SELECT *
            FROM members
            WHERE email=?
            AND role='admin'
        """, (email,))

        admin_user = cursor.fetchone()

        conn.close()

        if admin_user is None:

            flash(
                "Invalid Admin Email or Password.",
                "danger"
            )

            return redirect(
                url_for("admin.admin_login")
            )

        if admin_user["status"] != "active":

            flash(
                "Admin account is inactive.",
                "danger"
            )

            return redirect(
                url_for("admin.admin_login")
            )

        if not check_password_hash(
            admin_user["password"],
            password
        ):

            flash(
                "Invalid Admin Email or Password.",
                "danger"
            )

            return redirect(
                url_for("admin.admin_login")
            )

        # Clear previous student session
        session.clear()

        # Create admin session
        session["admin_id"] = admin_user["id"]
        session["admin_name"] = admin_user["fullname"]
        session["admin_email"] = admin_user["email"]
        session["admin_role"] = admin_user["role"]

        flash(
            f"Welcome {admin_user['fullname']}!",
            "success"
        )

        return redirect(
            url_for("admin.admin_dashboard")
        )

    return render_template(
        "admin_login.html"
    )


# =====================================================
# ADMIN DASHBOARD
# =====================================================

@admin.route("/admin/dashboard")
@admin_required
def admin_dashboard():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM members
        WHERE role='student'
    """)
    total_members = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM events
    """)
    total_events = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM gallery
    """)
    total_gallery = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM announcements
    """)
    total_announcements = cursor.fetchone()[0]

    cursor.execute("""
        SELECT *
        FROM members
        WHERE role='student'
        ORDER BY created_at DESC
        LIMIT 5
    """)
    recent_members = cursor.fetchall()

    cursor.execute("""
        SELECT *
        FROM announcements
        ORDER BY created_at DESC
        LIMIT 5
    """)
    recent_announcements = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_dashboard.html",
        admin=session["admin_name"],
        members=total_members,
        events=total_events,
        gallery=total_gallery,
        announcements=total_announcements,
        recent_members=recent_members,
        recent_announcements=recent_announcements
    )

# =====================================================
# VIEW MEMBERS
# =====================================================

@admin.route("/admin/members")
@admin_required
def admin_members():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM members
        WHERE role='student'
        ORDER BY fullname ASC
    """)

    members = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_members.html",
        members=members,
        admin=session["admin_name"]
    )

# =====================================================
# VIEW MEMBER
# =====================================================

@admin.route("/admin/member/<int:id>")
@admin_required
def view_member(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM members
        WHERE id=?
    """, (id,))

    member = cursor.fetchone()

    conn.close()

    if member is None:

        flash(
            "Member not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_members")
        )

    return render_template(

        "admin_view_member.html",

        member=member,

        admin=session["admin_name"]

    )

# =====================================================
# EDIT MEMBER
# =====================================================

@admin.route("/admin/member/edit/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_member(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM members
        WHERE id=?
    """, (id,))

    member = cursor.fetchone()

    if member is None:

        conn.close()

        flash(
            "Member not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_members")
        )

    if request.method == "POST":

        fullname = request.form.get(
            "fullname",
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

        status = request.form.get(
            "status",
            ""
        ).strip()

        # Check if email is already used by another member

        cursor.execute("""

            SELECT id

            FROM members

            WHERE email=?

            AND id<>?

        """, (

            email,

            id

        ))

        if cursor.fetchone():

            conn.close()

            flash(

                "Email already exists.",

                "danger"

            )

            return redirect(

                url_for(

                    "admin.edit_member",

                    id=id

                )

            )

        cursor.execute("""

            UPDATE members

            SET

                fullname=?,

                department=?,

                year=?,

                phone=?,

                email=?,

                status=?

            WHERE id=?

        """, (

            fullname,

            department,

            year,

            phone,

            email,

            status,

            id

        ))

        conn.commit()

        conn.close()

        flash(

            "Member updated successfully.",

            "success"

        )

        return redirect(

            url_for(

                "admin.view_member",

                id=id

            )

        )

    conn.close()

    return render_template(

        "admin_edit_member.html",

        member=member,

        admin=session["admin_name"]

    )

# =====================================================
# VIEW MEMBER ID CARD
# =====================================================

@admin.route("/admin/member/<int:id>/id-card")
@admin_required
def view_member_id(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM members

        WHERE id=?

    """, (id,))

    member = cursor.fetchone()

    conn.close()

    if member is None:

        flash("Member not found.", "danger")

        return redirect(url_for("admin.admin_members"))

    return render_template(

        "student_id.html",

        user=member

    )



# =====================================================
# CHANGE MEMBER STATUS
# =====================================================

@admin.route("/admin/member/status/<int:id>")
@admin_required
def member_status(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM members
        WHERE id=?
    """, (id,))

    member = cursor.fetchone()

    if not member:

        conn.close()

        flash(
            "Member not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_members")
        )

    if member["role"] == "admin":

        conn.close()

        flash(
            "Admin account status cannot be changed.",
            "warning"
        )

        return redirect(
            url_for("admin.admin_members")
        )

    new_status = (
        "inactive"
        if member["status"] == "active"
        else "active"
    )

    cursor.execute("""
        UPDATE members
        SET status=?
        WHERE id=?
    """, (
        new_status,
        id
    ))

    conn.commit()
    conn.close()

    flash(
        f"Member status changed to {new_status.title()}.",
        "success"
    )

    return redirect(
        url_for("admin.admin_members")
    )


# =====================================================
# DELETE MEMBER
# =====================================================

@admin.route("/admin/member/delete/<int:id>")
@admin_required
def delete_member(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM members
        WHERE id=?
    """, (id,))

    member = cursor.fetchone()

    if not member:

        conn.close()

        flash(
            "Member not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_members")
        )

    if member["role"] == "admin":

        conn.close()

        flash(
            "Admin account cannot be deleted.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_members")
        )

    cursor.execute("""
        DELETE FROM members
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    flash(
        "Member deleted successfully.",
        "success"
    )

    return redirect(
        url_for("admin.admin_members")
    )

# =====================================================
# VIEW EVENTS
# =====================================================

@admin.route("/admin/events")
@admin_required
def admin_events():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM events
        ORDER BY event_date DESC
    """)

    events = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_events.html",
        events=events,
        admin=session["admin_name"]
    )


# =====================================================
# ADD EVENT
# =====================================================

@admin.route("/admin/events/add", methods=["GET", "POST"])
@admin_required
def add_event():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        event_date = request.form.get("event_date")
        location = request.form.get("location", "").strip()

        image = request.files.get("image")

        filename = "default_event.jpg"

        if image and image.filename != "":

            if not allowed_file(image.filename):

                flash(
                    "Only PNG, JPG, JPEG, GIF and WEBP images are allowed.",
                    "danger"
                )

                return redirect(
                    url_for("admin.add_event")
                )

            filename = save_image(
                image,
                current_app.config["EVENT_UPLOAD_FOLDER"],
                str(session["admin_id"])
            )

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO events
            (
                title,
                description,
                event_date,
                location,
                image
            )
            VALUES
            (?, ?, ?, ?, ?)
        """, (
            title,
            description,
            event_date,
            location,
            filename
        ))

        conn.commit()
        conn.close()

        flash(
            "Event added successfully.",
            "success"
        )

        return redirect(
            url_for("admin.admin_events")
        )

    return render_template(
        "add_event.html",
        admin=session["admin_name"]
    )


# =====================================================
# DELETE EVENT
# =====================================================

@admin.route("/admin/events/delete/<int:id>")
@admin_required
def delete_event(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT image
        FROM events
        WHERE id=?
    """, (id,))

    event = cursor.fetchone()

    if not event:

        conn.close()

        flash(
            "Event not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_events")
        )

    delete_image(
        current_app.config["EVENT_UPLOAD_FOLDER"],
        event["image"]
    )

    cursor.execute("""
        DELETE FROM events
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    flash(
        "Event deleted successfully.",
        "success"
    )

    return redirect(
        url_for("admin.admin_events")
    )

# =====================================================
# VIEW GALLERY
# =====================================================

@admin.route("/admin/gallery")
@admin_required
def admin_gallery():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM gallery
        ORDER BY uploaded_at DESC
    """)

    images = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_gallery.html",
        admin=session["admin_name"],
        images=images
    )


# =====================================================
# ADD GALLERY IMAGE
# =====================================================

@admin.route("/admin/gallery/add", methods=["GET", "POST"])
@admin_required
def add_gallery():

    if request.method == "POST":

        title = request.form.get(
            "title",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        image = request.files.get("image")

        if not image or image.filename == "":

            flash(
                "Please select an image.",
                "danger"
            )

            return redirect(
                url_for("admin.add_gallery")
            )

        if not allowed_file(image.filename):

            flash(
                "Only PNG, JPG, JPEG, GIF and WEBP images are allowed.",
                "danger"
            )

            return redirect(
                url_for("admin.add_gallery")
            )

        filename = save_image(
            image,
            current_app.config["GALLERY_UPLOAD_FOLDER"],
            str(session["admin_id"])
        )

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO gallery
            (
                title,
                description,
                image
            )
            VALUES
            (?, ?, ?)
        """, (
            title,
            description,
            filename
        ))

        conn.commit()
        conn.close()

        flash(
            "Gallery image uploaded successfully.",
            "success"
        )

        return redirect(
            url_for("admin.admin_gallery")
        )

    return render_template(
        "add_gallery.html",
        admin=session["admin_name"]
    )


# =====================================================
# DELETE GALLERY IMAGE
# =====================================================

@admin.route("/admin/gallery/delete/<int:id>")
@admin_required
def delete_gallery(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT image
        FROM gallery
        WHERE id=?
    """, (id,))

    gallery = cursor.fetchone()

    if not gallery:

        conn.close()

        flash(
            "Gallery image not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_gallery")
        )

    delete_image(
        current_app.config["GALLERY_UPLOAD_FOLDER"],
        gallery["image"]
    )

    cursor.execute("""
        DELETE FROM gallery
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    flash(
        "Gallery image deleted successfully.",
        "success"
    )

    return redirect(
        url_for("admin.admin_gallery")
    )

# =====================================================
# VIEW ANNOUNCEMENTS
# =====================================================

@admin.route("/admin/announcements")
@admin_required
def admin_announcements():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM announcements
        ORDER BY created_at DESC
    """)

    announcements = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_announcements.html",
        announcements=announcements,
        admin=session["admin_name"]
    )


# =====================================================
# ADD ANNOUNCEMENT
# =====================================================

@admin.route("/admin/announcements/add", methods=["GET", "POST"])
@admin_required
def add_announcement():

    if request.method == "POST":

        title = request.form.get(
            "title",
            ""
        ).strip()

        message = request.form.get(
            "message",
            ""
        ).strip()

        if title == "" or message == "":

            flash(
                "Please fill all fields.",
                "danger"
            )

            return redirect(
                url_for("admin.add_announcement")
            )

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO announcements
            (
                title,
                message
            )
            VALUES
            (?, ?)
        """, (
            title,
            message
        ))

        conn.commit()
        conn.close()

        flash(
            "Announcement added successfully.",
            "success"
        )

        return redirect(
            url_for("admin.admin_announcements")
        )

    return render_template(
        "add_announcement.html",
        admin=session["admin_name"]
    )


# =====================================================
# EDIT ANNOUNCEMENT
# =====================================================

@admin.route("/admin/announcements/edit/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_announcement(id):

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        title = request.form.get(
            "title",
            ""
        ).strip()

        message = request.form.get(
            "message",
            ""
        ).strip()

        cursor.execute("""
            UPDATE announcements
            SET
                title=?,
                message=?
            WHERE id=?
        """, (
            title,
            message,
            id
        ))

        conn.commit()
        conn.close()

        flash(
            "Announcement updated successfully.",
            "success"
        )

        return redirect(
            url_for("admin.admin_announcements")
        )

    cursor.execute("""
        SELECT *
        FROM announcements
        WHERE id=?
    """, (id,))

    announcement = cursor.fetchone()

    conn.close()

    if announcement is None:

        flash(
            "Announcement not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_announcements")
        )

    return render_template(
        "edit_announcement.html",
        announcement=announcement,
        admin=session["admin_name"]
    )


# =====================================================
# DELETE ANNOUNCEMENT
# =====================================================

@admin.route("/admin/announcements/delete/<int:id>")
@admin_required
def delete_announcement(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM announcements
        WHERE id=?
    """, (id,))

    announcement = cursor.fetchone()

    if announcement is None:

        conn.close()

        flash(
            "Announcement not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_announcements")
        )

    cursor.execute("""
        DELETE FROM announcements
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    flash(
        "Announcement deleted successfully.",
        "success"
    )

    return redirect(
        url_for("admin.admin_announcements")
    )

# =====================================================
# ALLOWED IMAGE EXTENSIONS
# =====================================================

ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "gif",
    "webp"
}


def allowed_file(filename):

    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# =====================================================
# SAVE IMAGE
# =====================================================

def save_image(image, folder, prefix="file"):

    extension = image.filename.rsplit(".", 1)[1].lower()

    filename = secure_filename(
        f"{prefix}_{os.urandom(8).hex()}.{extension}"
    )

    os.makedirs(folder, exist_ok=True)

    image.save(
        os.path.join(folder, filename)
    )

    return filename


# =====================================================
# DELETE IMAGE
# =====================================================

def delete_image(folder, filename):

    if not filename:
        return

    # Don't delete default images
    default_images = {
        "default.png",
        "default.jpg",
        "default_event.jpg",
        "default_gallery.jpg"
    }

    if filename in default_images:
        return

    filepath = os.path.join(folder, filename)

    if os.path.exists(filepath):
        try:
            os.remove(filepath)
        except Exception:
            pass

# =====================================================
# ANALYTICS DASHBOARD
# =====================================================

@admin.route("/admin/analytics")
@admin_required
def admin_analytics():

    conn = get_connection()
    cursor = conn.cursor()

    # -------------------------------------------------
    # TOTAL MEMBERS
    # -------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM members
        WHERE role='student'
    """)

    total_members = cursor.fetchone()[0]

    # -------------------------------------------------
    # ACTIVE MEMBERS
    # -------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM members
        WHERE role='student'
        AND status='active'
    """)

    active_members = cursor.fetchone()[0]

    # -------------------------------------------------
    # INACTIVE MEMBERS
    # -------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM members
        WHERE role='student'
        AND status='inactive'
    """)

    inactive_members = cursor.fetchone()[0]

    # -------------------------------------------------
    # TOTAL EVENTS
    # -------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM events
    """)

    total_events = cursor.fetchone()[0]

    # -------------------------------------------------
    # TOTAL GALLERY IMAGES
    # -------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM gallery
    """)

    total_gallery = cursor.fetchone()[0]

    # -------------------------------------------------
    # TOTAL ANNOUNCEMENTS
    # -------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM announcements
    """)

    total_announcements = cursor.fetchone()[0]

    # -------------------------------------------------
    # DEPARTMENT-WISE MEMBERS
    # -------------------------------------------------

    cursor.execute("""
        SELECT department, COUNT(*) AS total
        FROM members
        WHERE role='student'
        GROUP BY department
        ORDER BY total DESC
    """)

    department_data = cursor.fetchall()

    department_labels = []
    department_values = []

    for row in department_data:

        department_labels.append(
            row["department"]
        )

        department_values.append(
            row["total"]
        )

    conn.close()

    # -------------------------------------------------
    # LOAD ANALYTICS PAGE
    # -------------------------------------------------

    return render_template(
        "admin_analytics.html",

        admin=session["admin_name"],

        total_members=total_members,

        active_members=active_members,

        inactive_members=inactive_members,

        total_events=total_events,

        total_gallery=total_gallery,

        total_announcements=total_announcements,

        department_labels=department_labels,

        department_values=department_values
    )



# =====================================================
# EXPORT MEMBERS TO EXCEL
# =====================================================

@admin.route("/admin/members/export")
@admin_required
def export_members():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            fullname,
            register_no,
            department,
            year,
            phone,
            email,
            status,
            created_at
        FROM members
        WHERE role='student'
        ORDER BY id ASC
    """)

    members = cursor.fetchall()

    conn.close()

    # =============================================
    # CREATE EXCEL WORKBOOK
    # =============================================

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Members"

    # =============================================
    # HEADINGS
    # =============================================

    headings = [
        "ID",
        "Full Name",
        "Register Number",
        "Department",
        "Year",
        "Phone",
        "Email",
        "Status",
        "Joined Date"
    ]

    sheet.append(headings)

    # =============================================
    # STYLE HEADINGS
    # =============================================

    for cell in sheet[1]:

        cell.font = Font(
            bold=True
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    # =============================================
    # ADD MEMBER DATA
    # =============================================

    for member in members:

        sheet.append([
            member["id"],
            member["fullname"],
            member["register_no"],
            member["department"],
            member["year"],
            member["phone"],
            member["email"],
            member["status"].title(),
            member["created_at"]
        ])

    # =============================================
    # COLUMN WIDTHS
    # =============================================

    sheet.column_dimensions["A"].width = 8
    sheet.column_dimensions["B"].width = 25
    sheet.column_dimensions["C"].width = 20
    sheet.column_dimensions["D"].width = 22
    sheet.column_dimensions["E"].width = 15
    sheet.column_dimensions["F"].width = 18
    sheet.column_dimensions["G"].width = 30
    sheet.column_dimensions["H"].width = 15
    sheet.column_dimensions["I"].width = 22

    # =============================================
    # SAVE EXCEL IN MEMORY
    # =============================================

    excel_file = BytesIO()

    workbook.save(excel_file)

    excel_file.seek(0)

    # =============================================
    # DOWNLOAD FILE
    # =============================================

    return send_file(
        excel_file,
        as_attachment=True,
        download_name="anti_drug_club_members.xlsx",
        mimetype=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        )
    )

# =====================================================
# ATTENDANCE MANAGEMENT
# =====================================================

@admin.route("/admin/attendance")
@admin_required
def admin_attendance():

    conn = get_connection()
    cursor = conn.cursor()

    # Get all events
    cursor.execute("""
        SELECT *
        FROM events
        ORDER BY event_date DESC
    """)

    events = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_attendance.html",
        admin=session.get("admin_name", "Admin"),
        events=events
    )


# =====================================================
# MARK ATTENDANCE
# =====================================================

@admin.route(
    "/admin/attendance/<int:event_id>",
    methods=["GET", "POST"]
)
@admin_required
def mark_attendance(event_id):

    conn = get_connection()
    cursor = conn.cursor()

    # -------------------------------------------------
    # GET EVENT
    # -------------------------------------------------

    cursor.execute("""
        SELECT *
        FROM events
        WHERE id=?
    """, (event_id,))

    event = cursor.fetchone()

    if event is None:

        conn.close()

        flash(
            "Event not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_attendance")
        )

    # -------------------------------------------------
    # GET ACTIVE STUDENT MEMBERS
    # -------------------------------------------------

    cursor.execute("""
        SELECT *
        FROM members
        WHERE role='student'
        AND status='active'
        ORDER BY fullname ASC
    """)

    members = cursor.fetchall()


    # =================================================
    # SAVE ATTENDANCE
    # =================================================

    if request.method == "POST":

        for member in members:

            field_name = (
                f"attendance_{member['id']}"
            )

            status = request.form.get(
                field_name,
                "absent"
            )

            # Only allow valid values
            if status not in (
                "present",
                "absent"
            ):

                status = "absent"

            # Check existing attendance
            cursor.execute("""
                SELECT id
                FROM attendance
                WHERE event_id=?
                AND member_id=?
            """, (
                event_id,
                member["id"]
            ))

            attendance_record = (
                cursor.fetchone()
            )

            # -----------------------------------------
            # UPDATE EXISTING RECORD
            # -----------------------------------------

            if attendance_record:

                cursor.execute("""
                    UPDATE attendance

                    SET
                        status=?,
                        marked_at=CURRENT_TIMESTAMP

                    WHERE event_id=?
                    AND member_id=?
                """, (
                    status,
                    event_id,
                    member["id"]
                ))

            # -----------------------------------------
            # INSERT NEW RECORD
            # -----------------------------------------

            else:

                cursor.execute("""
                    INSERT INTO attendance
                    (
                        event_id,
                        member_id,
                        status
                    )

                    VALUES (?, ?, ?)
                """, (
                    event_id,
                    member["id"],
                    status
                ))

        conn.commit()

        conn.close()

        flash(
            "Attendance saved successfully.",
            "success"
        )

        return redirect(
            url_for(
                "admin.mark_attendance",
                event_id=event_id
            )
        )


    # =================================================
    # GET EXISTING ATTENDANCE
    # =================================================

    cursor.execute("""
        SELECT
            member_id,
            status

        FROM attendance

        WHERE event_id=?
    """, (event_id,))

    attendance_rows = cursor.fetchall()


    # Convert attendance into dictionary
    attendance = {}

    for row in attendance_rows:

        attendance[row["member_id"]] = (
            row["status"]
        )


    # =================================================
    # ATTENDANCE STATISTICS
    # =================================================

    cursor.execute("""
        SELECT COUNT(*)

        FROM attendance

        WHERE event_id=?
        AND status='present'
    """, (event_id,))

    present_count = cursor.fetchone()[0]


    cursor.execute("""
        SELECT COUNT(*)

        FROM attendance

        WHERE event_id=?
        AND status='absent'
    """, (event_id,))

    absent_count = cursor.fetchone()[0]


    conn.close()


    # =================================================
    # LOAD ATTENDANCE PAGE
    # =================================================

    return render_template(
        "admin_mark_attendance.html",

        admin=session.get(
            "admin_name",
            "Admin"
        ),

        event=event,

        members=members,

        attendance=attendance,

        present_count=present_count,

        absent_count=absent_count
    )

# =====================================================
# ATTENDANCE HISTORY
# =====================================================

@admin.route("/admin/attendance/history")
@admin_required
def attendance_history():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            e.id,
            e.title,
            e.event_date,
            e.location,

            COUNT(a.id) AS total_marked,

            SUM(
                CASE
                    WHEN a.status='present'
                    THEN 1
                    ELSE 0
                END
            ) AS present_count,

            SUM(
                CASE
                    WHEN a.status='absent'
                    THEN 1
                    ELSE 0
                END
            ) AS absent_count

        FROM events e

        LEFT JOIN attendance a
        ON e.id = a.event_id

        GROUP BY
            e.id,
            e.title,
            e.event_date,
            e.location

        ORDER BY e.event_date DESC
    """)

    events = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_attendance_history.html",
        admin=session.get("admin_name", "Admin"),
        events=events
    )


# =====================================================
# VIEW EVENT ATTENDANCE REPORT
# =====================================================

@admin.route("/admin/attendance/report/<int:event_id>")
@admin_required
def attendance_report(event_id):

    conn = get_connection()
    cursor = conn.cursor()

    # Get event
    cursor.execute("""
        SELECT *
        FROM events
        WHERE id=?
    """, (event_id,))

    event = cursor.fetchone()

    if event is None:

        conn.close()

        flash(
            "Event not found.",
            "danger"
        )

        return redirect(
            url_for("admin.attendance_history")
        )

    # Get attendance records
    cursor.execute("""
        SELECT
            m.id,
            m.fullname,
            m.register_no,
            m.department,
            m.year,
            m.email,
            m.phone,
            m.profile_image,
            a.status,
            a.marked_at

        FROM attendance a

        JOIN members m
        ON a.member_id = m.id

        WHERE a.event_id=?

        ORDER BY m.fullname ASC
    """, (event_id,))

    records = cursor.fetchall()

    # Present count
    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE event_id=?
        AND status='present'
    """, (event_id,))

    present_count = cursor.fetchone()[0]

    # Absent count
    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE event_id=?
        AND status='absent'
    """, (event_id,))

    absent_count = cursor.fetchone()[0]

    total_marked = (
        present_count +
        absent_count
    )

    if total_marked > 0:

        attendance_percentage = round(
            (present_count / total_marked) * 100,
            1
        )

    else:

        attendance_percentage = 0

    conn.close()

    return render_template(
        "admin_attendance_report.html",

        admin=session.get(
            "admin_name",
            "Admin"
        ),

        event=event,
        records=records,

        present_count=present_count,
        absent_count=absent_count,
        total_marked=total_marked,

        attendance_percentage=
        attendance_percentage
    )

# =====================================================
# EXPORT ATTENDANCE TO EXCEL
# =====================================================

@admin.route(
    "/admin/attendance/export/<int:event_id>"
)
@admin_required
def export_attendance(event_id):

    conn = get_connection()
    cursor = conn.cursor()


    # =================================================
    # GET EVENT
    # =================================================

    cursor.execute("""
        SELECT *
        FROM events
        WHERE id=?
    """, (event_id,))

    event = cursor.fetchone()


    if event is None:

        conn.close()

        flash(
            "Event not found.",
            "danger"
        )

        return redirect(
            url_for(
                "admin.attendance_history"
            )
        )


    # =================================================
    # GET ATTENDANCE RECORDS
    # =================================================

    cursor.execute("""
        SELECT

            m.fullname,
            m.register_no,
            m.department,
            m.year,
            m.email,
            m.phone,

            a.status,
            a.marked_at

        FROM attendance a

        JOIN members m
        ON a.member_id = m.id

        WHERE a.event_id=?

        ORDER BY m.fullname ASC
    """, (event_id,))


    records = cursor.fetchall()

    conn.close()


    # =================================================
    # CREATE EXCEL WORKBOOK
    # =================================================

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Attendance Report"


    # =================================================
    # REPORT TITLE
    # =================================================

    sheet.merge_cells(
        "A1:H1"
    )

    title_cell = sheet["A1"]

    title_cell.value = (
        "ANTI DRUG CLUB - ATTENDANCE REPORT"
    )

    title_cell.font = Font(
        bold=True,
        size=16
    )

    title_cell.alignment = Alignment(
        horizontal="center"
    )


    # =================================================
    # EVENT INFORMATION
    # =================================================

    sheet["A3"] = "Event"

    sheet["B3"] = event["title"]


    sheet["A4"] = "Date"

    sheet["B4"] = (
        event["event_date"]
        or "Not Available"
    )


    sheet["A5"] = "Location"

    sheet["B5"] = (
        event["location"]
        or "Not Available"
    )


    sheet["A3"].font = Font(bold=True)
    sheet["A4"].font = Font(bold=True)
    sheet["A5"].font = Font(bold=True)


    # =================================================
    # TABLE HEADERS
    # =================================================

    headers = [

        "S.No",

        "Student Name",

        "Register Number",

        "Department",

        "Year",

        "Email",

        "Phone",

        "Status"

    ]


    header_row = 7


    for column, header in enumerate(
        headers,
        start=1
    ):

        cell = sheet.cell(
            row=header_row,
            column=column
        )

        cell.value = header

        cell.font = Font(
            bold=True
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )


    # =================================================
    # ATTENDANCE DATA
    # =================================================

    present_count = 0
    absent_count = 0


    for index, record in enumerate(
        records,
        start=1
    ):

        row = header_row + index


        status = (
            record["status"]
            or ""
        ).capitalize()


        if record["status"] == "present":

            present_count += 1


        elif record["status"] == "absent":

            absent_count += 1


        values = [

            index,

            record["fullname"],

            record["register_no"],

            record["department"],

            record["year"],

            record["email"],

            record["phone"],

            status

        ]


        for column, value in enumerate(
            values,
            start=1
        ):

            sheet.cell(
                row=row,
                column=column,
                value=value
            )


    # =================================================
    # SUMMARY
    # =================================================

    total_marked = (
        present_count +
        absent_count
    )


    if total_marked > 0:

        percentage = round(
            (
                present_count /
                total_marked
            ) * 100,
            1
        )

    else:

        percentage = 0


    summary_row = (
        header_row +
        len(records) +
        3
    )


    sheet.cell(
        row=summary_row,
        column=1,
        value="Attendance Summary"
    ).font = Font(
        bold=True,
        size=13
    )


    sheet.cell(
        row=summary_row + 1,
        column=1,
        value="Total Marked"
    )

    sheet.cell(
        row=summary_row + 1,
        column=2,
        value=total_marked
    )


    sheet.cell(
        row=summary_row + 2,
        column=1,
        value="Present"
    )

    sheet.cell(
        row=summary_row + 2,
        column=2,
        value=present_count
    )


    sheet.cell(
        row=summary_row + 3,
        column=1,
        value="Absent"
    )

    sheet.cell(
        row=summary_row + 3,
        column=2,
        value=absent_count
    )


    sheet.cell(
        row=summary_row + 4,
        column=1,
        value="Attendance %"
    )

    sheet.cell(
        row=summary_row + 4,
        column=2,
        value=f"{percentage}%"
    )


    # =================================================
    # COLUMN WIDTHS
    # =================================================

    widths = {

        "A": 10,
        "B": 28,
        "C": 20,
        "D": 20,
        "E": 12,
        "F": 30,
        "G": 18,
        "H": 15

    }


    for column, width in widths.items():

        sheet.column_dimensions[
            column
        ].width = width


    # =================================================
    # SAVE EXCEL IN MEMORY
    # =================================================

    excel_file = BytesIO()

    workbook.save(
        excel_file
    )

    excel_file.seek(0)


    # =================================================
    # SAFE FILE NAME
    # =================================================

    safe_title = "".join(

        character
        if character.isalnum()
        else "_"

        for character
        in event["title"]

    )


    filename = (
        f"{safe_title}_Attendance.xlsx"
    )


    # =================================================
    # SEND FILE
    # =================================================

    return send_file(

        excel_file,

        as_attachment=True,

        download_name=filename,

        mimetype=(
            "application/"
            "vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )

    )



# =====================================================
# EDIT EVENT
# =====================================================

@admin.route(
    "/admin/events/edit/<int:event_id>",
    methods=["GET", "POST"]
)
@admin_required
def edit_event(event_id):

    conn = get_connection()
    cursor = conn.cursor()

    # Get event
    cursor.execute("""
        SELECT *
        FROM events
        WHERE id=?
    """, (event_id,))

    event = cursor.fetchone()

    if event is None:

        conn.close()

        flash(
            "Event not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_events")
        )


    # =================================================
    # UPDATE EVENT
    # =================================================

    if request.method == "POST":

        title = request.form.get(
            "title",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        event_date = request.form.get(
            "event_date",
            ""
        ).strip()

        location = request.form.get(
            "location",
            ""
        ).strip()


        if not title:

            flash(
                "Event title is required.",
                "danger"
            )

            conn.close()

            return redirect(
                url_for(
                    "admin.edit_event",
                    event_id=event_id
                )
            )


        cursor.execute("""
            UPDATE events

            SET
                title=?,
                description=?,
                event_date=?,
                location=?

            WHERE id=?
        """, (
            title,
            description,
            event_date,
            location,
            event_id
        ))


        conn.commit()

        conn.close()


        flash(
            "Event updated successfully.",
            "success"
        )


        return redirect(
            url_for("admin.admin_events")
        )


    conn.close()


    return render_template(
        "edit_event.html",

        admin=session.get(
            "admin_name",
            "Admin"
        ),

        event=event
    )

# =====================================================
# ADMIN ACCOUNT SETTINGS
# =====================================================

@admin.route(
    "/admin/settings",
    methods=["GET", "POST"]
)
@admin_required
def admin_settings():

    conn = get_connection()
    cursor = conn.cursor()

    # =================================================
    # GET CURRENT ADMIN
    # =================================================

    admin_email = session.get("admin_email")

    if not admin_email:

        conn.close()

        flash(
            "Admin session not found. Please login again.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_logout")
        )


    cursor.execute("""
        SELECT *
        FROM members
        WHERE email=?
        AND role='admin'
    """, (admin_email,))

    admin_user = cursor.fetchone()


    if admin_user is None:

        conn.close()

        flash(
            "Administrator account not found.",
            "danger"
        )

        return redirect(
            url_for("admin.admin_logout")
        )


    # =================================================
    # CHANGE PASSWORD
    # =================================================

    if request.method == "POST":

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


        # ---------------------------------------------
        # CHECK EMPTY FIELDS
        # ---------------------------------------------

        if (
            not current_password
            or not new_password
            or not confirm_password
        ):

            flash(
                "Please fill in all password fields.",
                "danger"
            )

            conn.close()

            return redirect(
                url_for("admin.admin_settings")
            )


        # ---------------------------------------------
        # VERIFY CURRENT PASSWORD
        # ---------------------------------------------

        if not check_password_hash(
            admin_user["password"],
            current_password
        ):

            flash(
                "Current password is incorrect.",
                "danger"
            )

            conn.close()

            return redirect(
                url_for("admin.admin_settings")
            )


        # ---------------------------------------------
        # CHECK NEW PASSWORD MATCH
        # ---------------------------------------------

        if new_password != confirm_password:

            flash(
                "New password and confirmation do not match.",
                "danger"
            )

            conn.close()

            return redirect(
                url_for("admin.admin_settings")
            )


        # ---------------------------------------------
        # PASSWORD LENGTH
        # ---------------------------------------------

        if len(new_password) < 8:

            flash(
                "New password must contain at least 8 characters.",
                "danger"
            )

            conn.close()

            return redirect(
                url_for("admin.admin_settings")
            )


        # ---------------------------------------------
        # PREVENT SAME PASSWORD
        # ---------------------------------------------

        if check_password_hash(
            admin_user["password"],
            new_password
        ):

            flash(
                "New password must be different from the current password.",
                "danger"
            )

            conn.close()

            return redirect(
                url_for("admin.admin_settings")
            )


        # ---------------------------------------------
        # HASH NEW PASSWORD
        # ---------------------------------------------

        hashed_password = generate_password_hash(
            new_password
        )


        # ---------------------------------------------
        # UPDATE DATABASE
        # ---------------------------------------------

        cursor.execute("""
            UPDATE members
            SET password=?
            WHERE id=?
        """, (
            hashed_password,
            admin_user["id"]
        ))


        conn.commit()
        conn.close()


        flash(
            "Admin password changed successfully. Please login again.",
            "success"
        )


        # ---------------------------------------------
        # LOG ADMIN OUT
        # ---------------------------------------------

        session.clear()


        return redirect(
            url_for("admin.admin_login")
        )


    # =================================================
    # LOAD SETTINGS PAGE
    # =================================================

    conn.close()


    return render_template(
        "admin_settings.html",

        admin=session.get(
            "admin_name",
            "Admin"
        ),

        admin_user=admin_user
    )

# =====================================================
# ADMIN LOGOUT
# =====================================================

@admin.route("/admin/logout")
@admin_required
def admin_logout():

    session.pop("admin_id", None)
    session.pop("admin_name", None)
    session.pop("admin_email", None)
    session.pop("admin_role", None)

    flash(
        "Logged out successfully.",
        "success"
    )

    return redirect(
        url_for("admin.admin_login")
    )