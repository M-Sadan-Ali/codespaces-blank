from flask import Flask, render_template, request, redirect # Import necessary modules for web server, rendering, load HTML pages, read form data, and jump between URLs.
import sqlite3 # Import the library to interact with SQLite database

app = Flask(__name__) #  # Creates your main web application instance, which acts as the central hub handling all incoming traffic and page requests.

# Function to establish a connection to the database
def get_db():
    conn = sqlite3.connect('hangar_system.db') # Connects directly to the 'hangar_system.db' file on your computer, creating it automatically if it does not exist yet.
    conn.row_factory = sqlite3.Row # Allows accessing columns by name (e.g., row['tail'])
    return conn # open database connection back to whichever function called it so it can run SQL queries.

# Database setup: Runs when the app starts to ensure tables exist
with get_db() as conn:# opens up the secure pipeline to your database file (hangar_system.db) and assigns it to the nickname conn.
    # Create 'fleet' table to store aircraft data
    conn.execute('CREATE TABLE IF NOT EXISTS fleet (id INTEGER PRIMARY KEY AUTOINCREMENT, tail TEXT, model TEXT, status TEXT)')
    # Create 'logs' table to track maintenance tasks linked to aircraft
    conn.execute('CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, aircraft_id INTEGER, task TEXT, date TEXT)')

# Route for the Dashboard Home Pagewhen user write name it runs this home page 
@app.route('/')
def home():
    db = get_db() # Get database connection Calls your helper function to open the database pipeline door. It grabs that open key (conn) we talked about earlier and nicknames it db for this section.
    fleet = db.execute('SELECT * FROM fleet').fetchall() # Collect all of them together into one big list called fleet
    total_flights = len(fleet) # Calculate total fleet count
    # Count how many aircraft are currently 'Active'
    active_flights = db.execute("SELECT COUNT(*) FROM fleet WHERE status = 'Active'").fetchone()[0]
    # Count how many aircraft are currently in 'Maintenance'
    maint_flights = db.execute("SELECT COUNT(*) FROM fleet WHERE status = 'Maintenance'").fetchone()[0]
    # * mean "Grab ALL columns for every plane."Instead of typing: SELECT id, tail, model, status FROM fleetYou just type: SELECT * FROM fleet
    
    # Perform a JOIN to get maintenance history with the corresponding aircraft tail numbers
    history = db.execute('''
        SELECT fleet.tail, logs.task, logs.date 
        FROM logs 
        JOIN fleet ON logs.aircraft_id = fleet.id 
        ORDER BY logs.id DESC
    ''').fetchall()
    
    # It sends all the information your Python code just calculated directly into your HTML webpage so the user can see it on their screen.
    return render_template('index.html', 
                           fleet=fleet, # Takes the list of all your airplanes from Python and passes it to your HTML table loop ({% for plane in fleet %}).
                           history=history, #passes it to your HTML audit trail table ({% for row in history %}).
                           total=total_flights, # Takes the total number of planes you counted and plugs it straight into your HTML box ({{ total }}).
                           active=active_flights, #your HTML box ({{ active }}).
                           maint=maint_flights) #HTML box ({{ maint }}).

# Route to add a new aircraft to the fleet
@app.route('/add_plane', methods=['POST'])
def add_plane():
    db = get_db() # Connect to DB
    # Insert new record into 'fleet' table using form data
    db.execute('INSERT INTO fleet (tail, model, status) VALUES (?, ?, ?)', #? These are security placeholders. Instead of dropping the user's typed text directly into the database—which could cause bugs
               (request.form['tail'], request.form['model'], request.form['status']))# It reaches back into your HTML form inputs and extracts exactly what the user typed into the tail, model, and status boxes.
    db.commit() # Save changes
    return redirect('/') # Reload home page

# Route to add a maintenance log for a specific aircraft
@app.route('/add_log', methods=['POST'])
def add_log():
    db = get_db() # Connect to DB
    # Insert new record into 'logs' table
    db.execute('INSERT INTO logs (aircraft_id, task, date) VALUES (?, ?, ?)', 
               (request.form['aid'], request.form['task'], request.form['date']))
    db.commit() # Save changes
    return redirect('/') # Reload home page

# Route to delete an aircraft and its associated logs
@app.route('/delete/<int:id>') #<int:id> part is a variable placeholder. If a user clicks delete on plane number 5, the link automatically becomes /delete/5
def delete_plane(id):
    db = get_db() # Connect to DB
    db.execute('DELETE FROM fleet WHERE id = ?', (id,)) # Remove aircraft from fleet
    db.execute('DELETE FROM logs WHERE aircraft_id = ?', (id,)) # Remove all logs for that aircraft
    db.commit() # Save changes
    return redirect('/') # Reload home page

# Run the application
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080) # Start web server on specified port