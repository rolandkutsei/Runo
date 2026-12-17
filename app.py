from flask import Flask, render_template

from dashboard import app as dash_app

# from arvutused import main as arvuta_df

app = dash_app.server


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
