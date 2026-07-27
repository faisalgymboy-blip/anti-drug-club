from flask import Blueprint, render_template

# =====================================
# Main Blueprint
# =====================================

main = Blueprint("main", __name__)

# =====================================
# Home Page
# =====================================

@main.route("/")
def home():
    return render_template("index.html")

# =====================================
# About Page
# =====================================

@main.route("/about")
def about():
    return render_template("about.html")

# =====================================
# Activities Page
# =====================================

@main.route("/activities")
def activities():
    return render_template("activities.html")

# =====================================
# Public Gallery
# =====================================

@main.route("/public-gallery")
def public_gallery():
    return render_template("gallery.html")

# =====================================
# Contact Page
# =====================================

@main.route("/contact")
def contact():
    return render_template("contact.html")