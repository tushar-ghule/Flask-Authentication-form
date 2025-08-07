from flask import Flask, render_template, url_for, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager , login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError
 # import Flask class and render_template function from the library flask 
from flask_bcrypt import Bcrypt
import os 

app = Flask(__name__) # an webapp object of class Flask 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db' # This will create a database.db inside instance/ folder. 
app.config['SECRET_KEY'] = 'thisisasecretkey'
db = SQLAlchemy(app) # Provided DB the context of this app. 
bcrypt = Bcrypt(app) 

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
# Instance provided by the Flask_login to maintain user login session. (Part of the wrapper) 

# Doubt: How does this code block work?  
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
# We're not calling this method explicitly but this method will return DB uder object which has user_name and password.  

# To define DB table called 'user' and it's columns 
class User(db.Model, UserMixin): 
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), nullable=False, unique=True)
    password = db.Column(db.String(80), nullable=False)  

# Wrapper method RegisterForm to add logic for entering and validating entered username  
class RegisterForm(FlaskForm): 
    username = StringField(validators=[InputRequired(), Length(
        min=4, max=20)], render_kw={"placeholder": "Username"})

    password = PasswordField(validators=[InputRequired(), Length(
        min=4, max=20)], render_kw={"placeholder": "Password"})

    submit = SubmitField("Submit")

    # DB level validation for existing username 
    def validate_username(self, username): 
        existing_username = User.query.filter_by(
            username=username.data).first() 
        
        if existing_username: 
            raise ValidationError("That username already exist, Please choose a different one.")


# Wrapper method LoginForm (No validations)
class LoginForm(FlaskForm):
    username = StringField(validators=[InputRequired(), Length(
        min=4, max=20)], render_kw={"placeholder": "Username"})

    password = PasswordField(validators=[InputRequired(), Length(
        min=4, max=20)], render_kw={"placeholder": "Password"})

    submit = SubmitField("Login")


# when (/) root URL is accessed. 
@app.route("/") 
def home(): 
    return render_template("index.html") # renders index.html from /template folder 

# About page. 
@app.route("/about")
def about(): 
    return "<h2>This is the About page</h2>"

# Login page: 
@app.route("/login", methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        # To get the DB user object that has username and password 
        user = User.query.filter_by(username=form.username.data).first()
        if user: 
            # Valid User 
            if bcrypt.check_password_hash(user.password, form.password.data):
                # Password matches!
                # Login the user in login wrapper and redirect them to the dashboard  
                login_user(user) 
                return redirect(url_for('dashboard'))

    # Failure Coule be due to the length.  
    print('login validation failed!', form.errors)
    return render_template("login.html", form=form)

# Logout 
@app.route("/logout", methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# Sign up or register page. 
@app.route("/register", methods=['GET', 'POST'])
def register():
    # Reading what the user has entered to the form. 
    form = RegisterForm()
    print('Validating registration form')

    # Some debugging! 
    # print("DB Path:", app.config['SQLALCHEMY_DATABASE_URI'])
    # print("Resolved Absolute Path:", os.path.abspath(os.path.join(app.instance_path, 'database.db')))
    # print("Users in DB:", User.query.all())

    if form.validate_on_submit():
        # Hash (encrypt) the password before writing into the DB table. 
        hashed_password = bcrypt.generate_password_hash(form.password.data) #.decode('utf-8')
        new_user = User(username=form.username.data, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        # New user object added to the db. 
        print('adding a new user', form.username, hashed_password)
        return redirect(url_for('login')) 
    else: 
        print('Validation failed!', form.errors)
        print("Users in DB:", User.query.all())
        return render_template("register.html", form = form)

@app.route("/dashboard", methods=['GET', 'POST'])
@login_required
def dashboard():
    return render_template('dashboard.html')

# Main. 
if __name__ == "__main__":
    # When you do first time to create the 'user' table, run this piece of code: 
    # with app.app_context():
	    # db.create_all()
    app.run(debug=True) #starts Flask Development server N with debug = True to catch any errors when crashed. 

