from click import pause
from flask import (
    Flask, render_template, request, redirect, url_for, flash, session
)
from ext_connection import db
from model_tables import User, Content

from sqlalchemy import or_

from werkzeug.security import (
generate_password_hash, check_password_hash
)

from sqlalchemy.exc import IntegrityError

import re

import secrets

def add_sample_content():

    if Content.query.count() == 0:

        sample_items = [
            Content(
                title="Beginner Fitness Tips",
                category="Fitness Advice",
                content_type="article",
                access_level="free",
                content_body="Start with manageable excercise sessions. Warm up before excercise and gradually increase your activity. "


            ),

            Content(
                title="Healthy Living Basics",
                category="Healthy Living",
                content_type="article",
                access_level="free",
                content_body="Maintain a balanced diet, stay hydrated and aim for regular physical activity. "


            ),

            Content(
                title="Strength Training Guide",
                category="Training",
                content_type="video",
                access_level="free",
                content_body="A demonstration resource for beginner training techniques. "

            ),

            Content(
                title="Beginner Fitness Tips",
                category="Fitness Advice",
                content_type="article",
                access_level="free",
                content_body="Start with manageable excercise sessions. Warm up before excercise and gradually increase your activity. "

            ),

            Content(
                title="Advanced Training Guide",
                category="Training",
                content_type="video",
                access_level="premium",
                content_body="Advanced training support content"
            )
        ]

        db.session.add_all(sample_items)
        db.session.commit()

secret = (secrets.token_hex(30))

toka =  Flask(__name__)

#web configuration secret
toka.config["SECRET_KEY"] = secret

# website and database connection
toka.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///toka.db"

#tracking extra information
toka.config["SQLACHEMY_TRACK_MODIFICATIONS"] = False

#sqlalchemy and flask website connection
db.init_app(toka)

#homepage route
@toka.route("/")
def home():
    return render_template("home.html", full_name = session.get("full_name"))



@toka.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        #check required fields

        if not full_name or not email or not password:
            flash("Please complete all fields", "error")
            return redirect(url_for("register"))

        #check name length

        if len(full_name) > 100:
            flash("Full name must be less than 100 characters", "error")
            return redirect(url_for("register"))

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email address", "error")
            return redirect(url_for("register"))


        # check password length

        if len(password) < 8:
            flash("Password must be at least  8 characters", "error")
            return redirect(url_for("register"))



        #check if the email already exists

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email Address already exists", "error")
            return redirect(url_for("register"))


        #create new user

        new_user = User(
            full_name = full_name,
            email=email,
            password_hash = generate_password_hash(password),
            role = "member",
            membership_type = "free",
            membership_status = "active"
        )

        try:
            db.session.add(new_user)
            db.session.commit()

            flash("User created successfully", "success")
            return redirect(url_for("login"))

        except IntegrityError:
            db.session.rollback()
            flash("Unable to create new user, please try again", "error")
            return redirect(url_for("register"))


    return render_template("register.html")


@toka.route("/login", methods=["GET"
    , "POST"])
def login():

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")


        #find user

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):

            session.clear()
            session["user_id"] = user.user_id
            session["full_name"] = user.full_name
            session["user_role"] = user.role

            flash("Welcome back", "success")
            return redirect(url_for("dashboard"))

        else:
            flash("Incorrect email or password", "error")
            return redirect(url_for("login"))



    return render_template("login.html")

@toka.route("/logout")
def logout():
    session.clear()

    flash("You have been logged out", "success")

    return redirect(url_for("home"))

@toka.route("/dashboard")
def dashboard():

    #Check if user logged in

    if "user_id" not in session:
        flash("Please log in to access this page", "error")
        return redirect(url_for("login"))

    #find the logged in user

    get_user = db.session.get(User, session["user_id"])

    if get_user is None:
        session.clear()
        flash("Account not found. Please log in again", "error")
        return redirect(url_for("login"))


    return render_template("dashboard.html", logged_in_user=get_user)




@toka.route("/content")
def content_library():

    search = request.args.get("q", "").strip()

    #find logged in user if there is one
    user = None

    if "user_id" in session:
        user = db.session.get(User, session["user_id"])

        if user is None:
            session.clear()


    #check membership
    is_paid_member = (
        user is not None
        and user.membership_type == "premium"
        and user.membership_status == "active"
    )

    #get all content

    query = Content.query

    if search:
        query = query.filter(
            or_(
                Content.title.ilike(f"%{search}%"),
                Content.category.ilike(f"%{search}%"),
                Content.content_body.ilike(f"%{search}%")
            )
        )


    contents = query.order_by(Content.created_at.desc()).all()

    return render_template(
        "content.html",
        is_paid_member=is_paid_member,
        contents=contents,
        search=search

    )


@toka.route("/content/<int:content_id>")
def content_detail(content_id):

    content = db.session.get(Content, content_id)

    if content is None:
        flash("Content not found.", "error")
        return redirect(url_for("content_library"))

    user = None

    if "user_id" in session:
        user = db.session.get(User, session["user_id"])

    is_paid_member = (
        user is not None
        and user.membership_type == "paid"
        and user.membership_status == "active"
    )

    if content.access_level == "premium" and not is_paid_member:
        flash("You need a paid membership to view this content.", "error")
        return redirect(url_for("content_library"))

    return render_template("content_detail.html", content=content)






#start flask website
if __name__ == "__main__":
    with toka.app_context():
        db.create_all()
        add_sample_content()
        print("database created successfully")

    toka.run(debug=True)


