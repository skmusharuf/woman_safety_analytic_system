from app import create_app
from flask import render_template
from app.extensions import db

app = create_app()

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/test-profile")
def test_profile():
    return render_template("profile.html")


# create tables
with app.app_context():
    db.create_all()
    print("Tables created!")
print(app.url_map)
if __name__ == "__main__":
    app.run(debug=True)