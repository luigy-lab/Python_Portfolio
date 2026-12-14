import os

from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from flask import Flask, render_template, url_for, request, redirect, flash, abort
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
Bootstrap5(app)

# Config must be set BEFORE db.init_app(app)
# Set SECRET_KEY in your environment for real use; the fallback is for local dev only.
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-only-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database_name.db'


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "signin"


# CONFIGURE TABLES
class User(UserMixin, db.Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(250), nullable=False)

    passwords = relationship("Password", back_populates="user", cascade="all, delete-orphan")


class Password(db.Model):
    __tablename__ = "passwords"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    website: Mapped[str] = mapped_column(String(250), nullable=False)
    username: Mapped[str] = mapped_column(String(250), nullable=False, default="")
    text: Mapped[str] = mapped_column(String(250), nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="passwords")


# CREATE TABLES (after models are defined, outside the class bodies)
with app.app_context():
    db.create_all()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/passwords')
@login_required
def passwords():
    entries = db.session.execute(
        db.select(Password).where(Password.user_id == current_user.id).order_by(Password.website)
    ).scalars().all()
    return render_template("passwords.html", entries=entries)


@app.route('/passwords/add', methods=['POST'])
@login_required
def add_password():
    website = request.form.get('website', '').strip()
    username = request.form.get('username', '').strip()
    text = request.form.get('text', '')
    if not website or not text:
        flash("Website and password are required.", "warning")
    else:
        db.session.add(Password(website=website, username=username, text=text, user_id=current_user.id))
        db.session.commit()
        flash(f"Saved password for {website}.", "success")
    return redirect(url_for("passwords"))


@app.route('/passwords/delete/<int:entry_id>', methods=['POST'])
@login_required
def delete_password(entry_id):
    entry = db.session.get(Password, entry_id)
    if entry is None or entry.user_id != current_user.id:
        abort(404)
    db.session.delete(entry)
    db.session.commit()
    flash(f"Removed password for {entry.website}.", "info")
    return redirect(url_for("passwords"))


@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if current_user.is_authenticated:
        return redirect(url_for("passwords"))

    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        user = db.session.execute(db.select(User).where(User.email == email)).scalar()

        if user is None:
            # First time we see this email: create the account and sign in.
            user = User(email=email, password=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Account created. Welcome!", "success")
        elif check_password_hash(user.password, password):
            login_user(user)
        else:
            flash("Wrong password for that email.", "danger")
            return redirect(url_for("signin"))

        return redirect(request.args.get("next") or url_for("passwords"))

    return render_template("sign.html")


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
