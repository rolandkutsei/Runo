# ! Project RUNO

# Autorid: Roland Kutsei, Kevin Reinberg

# ? Kasutatud allikad:
# ? https://flask.palletsprojects.com/en/stable/
# ? https://dash.plotly.com/server-backends

# ? Tehisaru kasutamine:
# ? siin ei kasutanud

from flask import render_template

from dashboard import app as dash_app

app = dash_app.server


# Seome ur-li funktsiooniga
@app.route("/")
def index():
    # renderdame template kaustas oleva index.html
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
