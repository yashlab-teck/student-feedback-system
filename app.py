"""Online Student Feedback Collection System (Flask + MySQL/SQLite)."""
import csv
import io
import os
import time
from datetime import datetime, timezone
from functools import wraps

from flask import (Flask, Response, flash, jsonify, redirect, render_template,
                   request, session, url_for)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from sqlalchemy.exc import OperationalError
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()

RATING_FIELDS = [
    ("teaching", "Teaching quality"),
    ("content", "Course content"),
    ("interaction", "Faculty interaction"),
    ("overall", "Overall satisfaction"),
]


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="student")


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    faculty = db.Column(db.String(100), nullable=False)
    feedbacks = db.relationship("Feedback", backref="course",
                                cascade="all, delete-orphan")


class Feedback(db.Model):
    __table_args__ = (db.UniqueConstraint("user_id", "course_id"),)
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    teaching = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Integer, nullable=False)
    interaction = db.Column(db.Integer, nullable=False)
    overall = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))


def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not session.get("uid"):
                flash("Please log in first.", "warning")
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                flash("You are not authorised to view that page.", "danger")
                return redirect(url_for("index"))
            return view(*args, **kwargs)
        return wrapper
    return decorator


def init_database(app):
    """Create tables (retrying while MySQL starts) and seed demo data."""
    with app.app_context():
        for attempt in range(15):
            try:
                db.create_all()
                break
            except OperationalError:
                app.logger.warning("Database not ready (attempt %s)", attempt + 1)
                time.sleep(3)
        else:
            raise RuntimeError("Could not connect to the database")

        admin_email = os.getenv("ADMIN_EMAIL", "admin@college.edu")
        if not User.query.filter_by(email=admin_email).first():
            db.session.add(User(
                name="Administrator", email=admin_email, role="admin",
                password_hash=generate_password_hash(
                    os.getenv("ADMIN_PASSWORD", "admin123"))))
        if Course.query.count() == 0:
            db.session.add_all([
                Course(name="Cloud Computing Technology (24BECSE501)", faculty="Rangaswamy H"),
                Course(name="Big Data Tools and Techniques (24BECSE502)", faculty="Dr. Gouri Mirji"),
                Course(name="Machine Learning (24BECSE503)", faculty="Mr. Anand"),
                Course(name="Formal Languages and Automata Theory (24BECSE504)", faculty="Sheela C R"),
                Course(name="Digital Marketing (24BECSE505)", faculty="Priya M M"),
                Course(name="Professional Ethics and Human Values (24BECSE506)", faculty="Priya M M"),
                Course(name="Data Mining and Wrangling (24BECSE521)", faculty="Dr. P Vanajakshi"),
                Course(name="Software Testing (25BECSE522)", faculty="Dr. P Kavitha"),
                Course(name="Foundations of DevOps (25BECSE533)", faculty="Kruthi T C"),
            ])
        db.session.commit()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///feedback.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    init_database(app)

    # ---------- public ----------
    @app.route("/")
    def index():
        if session.get("uid"):
            return redirect(url_for("admin_home" if session["role"] == "admin"
                                    else "dashboard"))
        return render_template("index.html")

    @app.route("/health")
    def health():
        return jsonify(status="ok")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not name or "@" not in email or len(password) < 6:
                flash("Enter a name, a valid email and a password of 6+ characters.",
                      "danger")
            elif User.query.filter_by(email=email).first():
                flash("That email is already registered.", "danger")
            else:
                db.session.add(User(name=name, email=email, role="student",
                                    password_hash=generate_password_hash(password)))
                db.session.commit()
                flash("Registration successful. Please log in.", "success")
                return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password_hash,
                                            request.form.get("password", "")):
                session.clear()
                session.update(uid=user.id, name=user.name, role=user.role)
                return redirect(url_for("index"))
            flash("Invalid email or password.", "danger")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("login"))

    # ---------- student ----------
    @app.route("/dashboard")
    @login_required("student")
    def dashboard():
        done = {f.course_id for f in Feedback.query.filter_by(user_id=session["uid"])}
        return render_template("dashboard.html", courses=Course.query.all(), done=done)

    @app.route("/feedback/<int:course_id>", methods=["GET", "POST"])
    @login_required("student")
    def feedback(course_id):
        course = db.get_or_404(Course, course_id)
        if Feedback.query.filter_by(user_id=session["uid"], course_id=course_id).first():
            flash("You have already submitted feedback for this course.", "warning")
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            try:
                ratings = {k: int(request.form[k]) for k, _ in RATING_FIELDS}
                assert all(1 <= v <= 5 for v in ratings.values())
            except (KeyError, ValueError, AssertionError):
                flash("Please give every question a rating from 1 to 5.", "danger")
                return render_template("feedback.html", course=course,
                                       fields=RATING_FIELDS)
            db.session.add(Feedback(user_id=session["uid"], course_id=course_id,
                                    comments=request.form.get("comments", "")[:500],
                                    **ratings))
            db.session.commit()
            flash("Thank you! Your feedback was submitted.", "success")
            return redirect(url_for("dashboard"))
        return render_template("feedback.html", course=course, fields=RATING_FIELDS)

    # ---------- admin ----------
    @app.route("/admin")
    @login_required("admin")
    def admin_home():
        rows = []
        for c in Course.query.all():
            avg = db.session.query(func.avg(Feedback.overall)).filter_by(
                course_id=c.id).scalar()
            rows.append((c, len(c.feedbacks), round(avg, 2) if avg else None))
        stats = dict(students=User.query.filter_by(role="student").count(),
                     courses=Course.query.count(), feedbacks=Feedback.query.count())
        return render_template("admin_home.html", rows=rows, stats=stats)

    @app.route("/admin/courses", methods=["GET", "POST"])
    @login_required("admin")
    def admin_courses():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            faculty = request.form.get("faculty", "").strip()
            if name and faculty:
                db.session.add(Course(name=name, faculty=faculty))
                db.session.commit()
                flash("Course added.", "success")
            else:
                flash("Course name and faculty are required.", "danger")
            return redirect(url_for("admin_courses"))
        return render_template("admin_courses.html", courses=Course.query.all())

    @app.route("/admin/courses/<int:course_id>/delete", methods=["POST"])
    @login_required("admin")
    def delete_course(course_id):
        db.session.delete(db.get_or_404(Course, course_id))
        db.session.commit()
        flash("Course deleted.", "success")
        return redirect(url_for("admin_courses"))

    @app.route("/admin/results/<int:course_id>")
    @login_required("admin")
    def admin_results(course_id):
        course = db.get_or_404(Course, course_id)
        averages = []
        for key, label in RATING_FIELDS:
            avg = db.session.query(func.avg(getattr(Feedback, key))).filter_by(
                course_id=course_id).scalar()
            averages.append((label, round(avg, 2) if avg else 0))
        return render_template("admin_results.html", course=course,
                               averages=averages, feedbacks=course.feedbacks)

    @app.route("/admin/export")
    @login_required("admin")
    def export_csv():
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["Course", "Faculty", "Student", *[l for _, l in RATING_FIELDS],
                         "Comments", "Submitted (UTC)"])
        for f, c, u in (db.session.query(Feedback, Course, User)
                        .join(Course, Feedback.course_id == Course.id)
                        .join(User, Feedback.user_id == User.id)):
            writer.writerow([c.name, c.faculty, u.name,
                             *[getattr(f, k) for k, _ in RATING_FIELDS],
                             f.comments, f.created_at])
        return Response(out.getvalue(), mimetype="text/csv", headers={
            "Content-Disposition": "attachment; filename=feedback_report.csv"})

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)
