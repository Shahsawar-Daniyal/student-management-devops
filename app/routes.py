"""Routes for the Student Management System (Add, View, Update, Delete)."""
from flask import (Blueprint, flash, jsonify, redirect, render_template,
                   request, url_for)
from sqlalchemy.exc import IntegrityError

from .models import Student, db

bp = Blueprint("students", __name__)

FIELDS = ("name", "roll_no", "email", "department", "semester")


def _validate(form):
    """Return (data, errors) after basic validation of the submitted form."""
    data = {f: (form.get(f) or "").strip() for f in FIELDS}
    errors = [f"{f.replace('_', ' ').title()} is required."
              for f in FIELDS if not data[f]]
    if data["email"] and "@" not in data["email"]:
        errors.append("Email must be a valid email address.")
    if data["semester"]:
        if not data["semester"].isdigit() or not 1 <= int(data["semester"]) <= 8:
            errors.append("Semester must be a number from 1 to 8.")
    return data, errors


@bp.route("/health")
def health():
    """Health-check endpoint used by Docker and monitoring."""
    return jsonify(status="ok"), 200


# ---------- VIEW all students ----------
@bp.route("/")
def index():
    q = request.args.get("q", "").strip()
    query = Student.query
    if q:  # search by name, roll number or department
        like = f"%{q}%"
        query = query.filter(db.or_(Student.name.ilike(like),
                                    Student.roll_no.ilike(like),
                                    Student.department.ilike(like)))
    students = query.order_by(Student.id).all()
    return render_template("index.html", students=students, q=q)


# ---------- ADD a student ----------
@bp.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data, errors = _validate(request.form)
        if not errors:
            student = Student(**{**data, "semester": int(data["semester"])})
            db.session.add(student)
            try:
                db.session.commit()
                flash(f"Student '{student.name}' added successfully.", "success")
                return redirect(url_for("students.index"))
            except IntegrityError:
                db.session.rollback()
                errors.append("A student with this roll number already exists.")
        for e in errors:
            flash(e, "error")
        return render_template("form.html", student=data, action="Add"), 400
    return render_template("form.html", student={}, action="Add")


# ---------- UPDATE a student ----------
@bp.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    student = db.get_or_404(Student, student_id)
    if request.method == "POST":
        data, errors = _validate(request.form)
        if not errors:
            for field in FIELDS:
                setattr(student, field, data[field])
            student.semester = int(data["semester"])
            try:
                db.session.commit()
                flash(f"Student '{student.name}' updated successfully.", "success")
                return redirect(url_for("students.index"))
            except IntegrityError:
                db.session.rollback()
                errors.append("A student with this roll number already exists.")
        for e in errors:
            flash(e, "error")
        return render_template("form.html", student={**data, "id": student_id},
                               action="Update"), 400
    return render_template("form.html", student=student.to_dict(), action="Update")


# ---------- DELETE a student ----------
@bp.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    student = db.get_or_404(Student, student_id)
    db.session.delete(student)
    db.session.commit()
    flash(f"Student '{student.name}' deleted.", "success")
    return redirect(url_for("students.index"))


# ---------- JSON API (used for testing / integration) ----------
@bp.route("/api/students")
def api_students():
    return jsonify([s.to_dict() for s in Student.query.order_by(Student.id)])
