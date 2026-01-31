from flask import Flask, render_template, request, redirect, url_for
from pose_detection import detect_headpose
import threading

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/model')
def model_page():
    return render_template('model.html')

@app.route('/start_detection')
def start_detection():
    # Run the detection in a separate thread
    threading.Thread(target=detect_headpose).start()
    return redirect(url_for('model_page'))

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        # For now, just display an alert without saving to DB
        return '''
            <script>
                alert("Message received successfully!");
                window.location.href = "/contact";
            </script>
        '''
    return render_template('contact.html')


if __name__ == "__main__":
    app.run(debug=True)
