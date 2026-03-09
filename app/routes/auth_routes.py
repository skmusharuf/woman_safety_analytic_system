from flask import Blueprint, request, jsonify, session, render_template
from app.extensions import db
from app.models import Admin, AuditLog
from app.models.audit_log import log_event
from app.models.user import User
from app.utils.decorators import login_required
from app.utils.security import encrypt_data

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# =============================
# ADMIN LOGIN API
# =============================
@auth_bp.route("/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    admin = Admin.query.filter_by(username=username).first()

    if not admin or not admin.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    session["admin_logged_in"] = True
    session["admin_id"] = admin.id
    session["admin_username"] = username

    from app.models.audit_log import log_event

    log_event(
    action=f"Admin login: {admin.username}",
    user_id=admin.id,
    role="ADMIN"
)

    return jsonify({"message": "Admin logged in successfully"})


# =============================
# ADMIN LOGOUT
# =============================
@auth_bp.route("/admin/logout", methods=["POST"])
def admin_logout():
    username = session.get("admin_username")

    if username:
        log = AuditLog(action="Admin Logout", actor=username)
        db.session.add(log)
        db.session.commit()

    session.clear()
    return jsonify({"message": "Logged out successfully"})


# =============================
# ADMIN LOGIN PAGE
# =============================
@auth_bp.route("/admin-login")
def admin_login_page():
    return render_template("admin_login.html")


# =============================
# USER REGISTER API
# =============================
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")
    name = data.get("name")

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 400

    user = User(email=email, name=name)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"})


# =============================
# USER LOGIN API
# =============================
@auth_bp.route("/user/login", methods=["POST"])
def user_login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    session["user_id"] = user.id

    return jsonify({
        "message": "Login successful",
        "redirect": "/profile" if not user.profile_completed else "/dashboard"
    })


# =============================
# PROFILE UPDATE API
# =============================
@auth_bp.route("/profile/update", methods=["POST"])
@login_required
def update_profile():
    data = request.get_json()
    user = User.query.get(session["user_id"])

    if data.get("phone"):
        user.phone = encrypt_data(data.get("phone"))

    if data.get("emergency_email_1"):
        user.emergency_email_1 = encrypt_data(data.get("emergency_email_1"))

    if data.get("emergency_email_2"):
        user.emergency_email_2 = encrypt_data(data.get("emergency_email_2"))

    user.profile_completed = True
    db.session.commit()

    return jsonify({"message": "Profile updated successfully"})


# =============================
# PAGE ROUTES (HTML)
# =============================
@auth_bp.route("/login")
def login_page():
    return render_template("login.html")


@auth_bp.route("/register")
def register_page():
    return render_template("register.html")


@auth_bp.route("/profile")
@login_required
def profile_page():
    from app.utils.security import decrypt_data

    user = User.query.get(session["user_id"])

    return render_template(
        "profile.html",
        phone=decrypt_data(user.phone) if user.phone else "",
        email1=decrypt_data(user.emergency_email_1) if user.emergency_email_1 else "",
        email2=decrypt_data(user.emergency_email_2) if user.emergency_email_2 else "",
        profile_completed=user.profile_completed
    )
# =============================
# ADMIN REGISTER PAGE
# =============================



# =============================
# ADMIN REGISTER API
# =============================
@auth_bp.route("/admin/create", methods=["GET", "POST"])
def create_admin():

    if request.method == "GET":
        return render_template("admin_register.html")

    # POST logic
    username = request.form.get("username")
    password = request.form.get("password")

    if Admin.query.filter_by(username=username).first():
        return "Admin already exists"

    admin = Admin(username=username)
    admin.set_password(password)

    db.session.add(admin)
    db.session.commit()

    from flask import redirect, url_for
    return redirect(url_for("auth.admin_login_page"))
@auth_bp.route("/admin-register")
def admin_register_page():
    return render_template("admin_register.html")