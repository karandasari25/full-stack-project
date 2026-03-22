from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'super_secret_crowdsolve_key'
UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.context_processor
def utility_processor():
    def get_priority(votes):
        if votes >= 100:
            return 'Critical'
        elif votes >= 50:
            return 'High'
        elif votes >= 10:
            return 'Medium'
        return 'Low'

    def get_priority_color(priority):
        colors = {
            'Critical': 'danger',
            'High': 'warning',
            'Medium': 'primary',
            'Low': 'secondary'
        }
        return colors.get(priority, 'secondary')

    return {'get_priority': get_priority, 'get_priority_color': get_priority_color}

@app.route('/')
def index():
    conn = get_db_connection()
    # Get recent issues and some stats for the homepage
    recent_issues = conn.execute('SELECT * FROM issues ORDER BY created_at DESC LIMIT 3').fetchall()
    stats = {
        'total': conn.execute('SELECT COUNT(*) FROM issues').fetchone()[0],
        'resolved': conn.execute('SELECT COUNT(*) FROM issues WHERE status = "Resolved"').fetchone()[0],
        'users': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    }
    conn.close()
    return render_template('index.html', recent_issues=recent_issues, stats=stats)


# --- Authentication Routes ---

@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        # Secret role assignment for demo purposes
        role = 'citizen'
        if 'admin' in email.lower():
            role = 'admin'

        error = None
        if not name or not email or not password:
            error = 'All fields are required.'

        if error is None:
            try:
                conn = get_db_connection()
                conn.execute(
                    'INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
                    (name, email, generate_password_hash(password), role)
                )
                conn.commit()
                # Create default admin user if first register
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                error = f"Email {email} is already registered."
            finally:
                conn.close()
        flash(error, 'danger')
    return render_template('register.html')

@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        error = None
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()

        if user is None:
            error = 'Incorrect email.'
        elif not check_password_hash(user['password'], password):
            error = 'Incorrect password.'

        if error is None and user is not None:
            session.clear()
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['role'] = user['role']
            return redirect(url_for('index'))
        flash(error, 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


# --- Citizen Issue Management Routes ---

@app.route('/report')
def report():
    if 'user_id' not in session:
        flash('Please log in to report an issue.', 'warning')
        return redirect(url_for('login'))
    return render_template('report_issue.html')

@app.route('/submit_issue', methods=['POST'])
def submit_issue():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    title = request.form['title']
    category = request.form['category']
    location = request.form['location']
    description = request.form['description']
    
    # Handle image upload optionally
    image_filename = None
    if 'image' in request.files:
        file = request.files['image']
        if file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            image_filename = filename

    conn = get_db_connection()
    conn.execute('''
        INSERT INTO issues (title, category, location, description, image, user_id) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (title, category, location, description, image_filename, session['user_id']))
    conn.commit()
    conn.close()
    
    flash('Your issue has been reported successfully!', 'success')
    return redirect(url_for('issues'))

@app.route('/issues')
def issues():
    conn = get_db_connection()
    all_issues = conn.execute('SELECT * FROM issues ORDER BY votes DESC, created_at DESC').fetchall()
    conn.close()
    return render_template('issues.html', issues=all_issues)

@app.route('/issue/<int:id>')
def issue_detail(id):
    conn = get_db_connection()
    issue = conn.execute('SELECT * FROM issues WHERE id = ?', (id,)).fetchone()
    if issue is None:
        conn.close()
        flash('Issue not found!', 'danger')
        return redirect(url_for('issues'))
        
    # Fetch user who reported
    reporter = conn.execute('SELECT name FROM users WHERE id = ?', (issue['user_id'],)).fetchone()
    conn.close()
    return render_template('issue_detail.html', issue=issue, reporter=reporter['name'])

@app.route('/vote/<int:issue_id>', methods=['POST'])
def vote(issue_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    user_id = session['user_id']
    conn = get_db_connection()
    
    try:
        # Prevent multiple votes by relying on UNIQUE constraint (user_id, issue_id)
        conn.execute('INSERT INTO votes (user_id, issue_id) VALUES (?, ?)', (user_id, issue_id))
        conn.execute('UPDATE issues SET votes = votes + 1 WHERE id = ?', (issue_id,))
        conn.commit()
        # Fetch updated vote count
        new_votes = conn.execute('SELECT votes FROM issues WHERE id = ?', (issue_id,)).fetchone()[0]
        return jsonify({'success': True, 'new_votes': new_votes})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'You have already voted for this issue.'}), 400
    finally:
        conn.close()

# --- Admin Routes ---

@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))

    conn = get_db_connection()
    issues = conn.execute('SELECT * FROM issues ORDER BY created_at DESC').fetchall()
    stats = {
        'total': conn.execute('SELECT COUNT(*) FROM issues').fetchone()[0],
        'pending': conn.execute('SELECT COUNT(*) FROM issues WHERE status = "Pending"').fetchone()[0],
        'in_progress': conn.execute('SELECT COUNT(*) FROM issues WHERE status = "In Progress"').fetchone()[0],
        'resolved': conn.execute('SELECT COUNT(*) FROM issues WHERE status = "Resolved"').fetchone()[0]
    }
    conn.close()
    return render_template('admin_dashboard.html', issues=issues, stats=stats)

@app.route('/update_status/<int:issue_id>', methods=['POST'])
def update_status(issue_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['Pending', 'In Progress', 'Resolved']:
        return jsonify({'error': 'Invalid status'}), 400

    conn = get_db_connection()
    conn.execute('UPDATE issues SET status = ? WHERE id = ?', (new_status, issue_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'new_status': new_status})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
