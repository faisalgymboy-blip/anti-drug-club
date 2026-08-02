import sqlite3
import os

from werkzeug.security import generate_password_hash


# =====================================================
# DATABASE CONFIGURATION
# =====================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATABASE_FOLDER = os.path.join(
    BASE_DIR,
    "database"
)

DATABASE_PATH = os.path.join(
    DATABASE_FOLDER,
    "antidrugclub.db"
)


# =====================================================
# CREATE DATABASE FOLDER
# =====================================================

os.makedirs(
    DATABASE_FOLDER,
    exist_ok=True
)


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():

    conn = sqlite3.connect(
        DATABASE_PATH
    )

    conn.row_factory = sqlite3.Row

    # Enable SQLite foreign keys
    conn.execute(
        "PRAGMA foreign_keys = ON"
    )

    return conn


# =====================================================
# CREATE TABLES
# =====================================================

def create_tables():

    conn = get_connection()

    cursor = conn.cursor()


    try:

        # =================================================
        # MEMBERS TABLE
        # =================================================

        cursor.execute("""

            CREATE TABLE IF NOT EXISTS members(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                fullname TEXT NOT NULL,

                register_no TEXT UNIQUE NOT NULL,

                department TEXT NOT NULL,

                year TEXT NOT NULL,

                phone TEXT NOT NULL,

                email TEXT UNIQUE NOT NULL,

                password TEXT NOT NULL,

                role TEXT NOT NULL DEFAULT 'student',

                status TEXT NOT NULL DEFAULT 'active',

                profile_image TEXT DEFAULT 'default.png',

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )

        """)


        # =================================================
        # EVENTS TABLE
        # =================================================

        cursor.execute("""

            CREATE TABLE IF NOT EXISTS events(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                title TEXT NOT NULL,

                description TEXT,

                event_date TEXT,

                location TEXT,

                image TEXT DEFAULT 'default_event.jpg',

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )

        """)


        # =================================================
        # GALLERY TABLE
        # =================================================

        cursor.execute("""

            CREATE TABLE IF NOT EXISTS gallery(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                title TEXT NOT NULL,

                description TEXT,

                image TEXT NOT NULL,

                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )

        """)


        # =================================================
        # ANNOUNCEMENTS TABLE
        # =================================================

        cursor.execute("""

            CREATE TABLE IF NOT EXISTS announcements(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                title TEXT NOT NULL,

                message TEXT NOT NULL,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )

        """)


        # =================================================
        # ATTENDANCE TABLE
        # =================================================

        cursor.execute("""

            CREATE TABLE IF NOT EXISTS attendance(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                event_id INTEGER NOT NULL,

                member_id INTEGER NOT NULL,

                status TEXT NOT NULL DEFAULT 'absent',

                marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (event_id)
                REFERENCES events(id)
                ON DELETE CASCADE,

                FOREIGN KEY (member_id)
                REFERENCES members(id)
                ON DELETE CASCADE,

                UNIQUE(event_id, member_id)

            )

        """)


        # =================================================
        # CHECK DEFAULT ADMIN
        # =================================================

        cursor.execute("""

            SELECT *

            FROM members

            WHERE email=?

            AND role='admin'

        """, (

            "admin@adc.com",

        ))


        admin = cursor.fetchone()


        # =================================================
        # CREATE DEFAULT ADMIN
        # =================================================

        if admin is None:

            # ---------------------------------------------
            # GET PASSWORD FROM ENVIRONMENT
            # ---------------------------------------------

            default_admin_password = os.environ.get(
                "DEFAULT_ADMIN_PASSWORD"
            )


            # ---------------------------------------------
            # REQUIRE SECURE INITIAL PASSWORD
            # ---------------------------------------------

            if not default_admin_password:

                print(
                    "⚠️ Default admin was not created."
                )

                print(
                    "⚠️ Set DEFAULT_ADMIN_PASSWORD "
                    "environment variable first."
                )

            elif len(default_admin_password) < 8:

                print(
                    "⚠️ Default admin was not created."
                )

                print(
                    "⚠️ DEFAULT_ADMIN_PASSWORD must "
                    "contain at least 8 characters."
                )

            else:

                # -----------------------------------------
                # HASH PASSWORD
                # -----------------------------------------

                hashed_password = (
                    generate_password_hash(
                        default_admin_password
                    )
                )


                # -----------------------------------------
                # INSERT ADMIN
                # -----------------------------------------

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
                        status,
                        profile_image
                    )

                    VALUES
                    (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

                """, (

                    "Administrator",

                    "ADMIN001",

                    "Administration",

                    "Admin",

                    "9999999999",

                    "admin@adc.com",

                    hashed_password,

                    "admin",

                    "active",

                    "default.png"

                ))


                print(
                    "✅ Default Admin Created"
                )


        else:

            print(
                "✅ Administrator Account Found"
            )


        # =================================================
        # SAVE DATABASE CHANGES
        # =================================================

        conn.commit()


        # =================================================
        # SUCCESS MESSAGE
        # =================================================

        print(
            "======================================="
        )

        print(
            "✅ Anti Drug Club Database Ready"
        )

        print(
            "✅ Members Table Ready"
        )

        print(
            "✅ Events Table Ready"
        )

        print(
            "✅ Gallery Table Ready"
        )

        print(
            "✅ Announcements Table Ready"
        )

        print(
            "✅ Attendance Table Ready"
        )

        print(
            "======================================="
        )


    # =====================================================
    # DATABASE ERROR
    # =====================================================

    except sqlite3.Error as error:

        conn.rollback()

        print(
            "❌ Database Error:"
        )

        print(
            error
        )

        raise


    # =====================================================
    # CLOSE CONNECTION
    # =====================================================

    finally:

        conn.close()


# =====================================================
# RUN DATABASE DIRECTLY
# =====================================================

if __name__ == "__main__":

    create_tables()