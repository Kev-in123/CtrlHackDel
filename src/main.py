from flask import Flask, render_template
import re
import os

# Get the absolute path to the src directory
base_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(base_dir, 'templates')
static_dir = os.path.join(base_dir, 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)


@app.route("/")
def index():
    return render_template('home.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)