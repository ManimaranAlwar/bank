from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'bank.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Transaction Model
class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    balance_after = db.Column(db.Float)

# Initialize Database
with app.app_context():
    db.create_all()

STARTING_BALANCE = 5000.0

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data', methods=['GET'])
def get_data():
    transactions = Transaction.query.order_by(Transaction.timestamp.asc()).all()
    tx_list = []
    for t in transactions:
        tx_list.append({
            'id': t.id,
            'type': t.type,
            'amount': t.amount,
            'description': t.description,
            'timestamp': t.timestamp.strftime("%Y-%m-%dT%H:%M:%S"),
            'balance': t.balance_after
        })
    return jsonify(tx_list)

@app.route('/api/transaction', methods=['POST'])
def add_transaction():
    data = request.json
    
    # Calculate new balance based on last entry
    last_tx = Transaction.query.order_by(Transaction.id.desc()).first()
    current_bal = last_tx.balance_after if last_tx else STARTING_BALANCE
    
    amount = float(data['amount'])
    if data['type'] == 'Withdraw' and amount > current_bal:
        return jsonify({"isOk": False, "error": "Insufficient funds"}), 400
        
    new_bal = current_bal + amount if data['type'] == 'Deposit' else current_bal - amount

    new_entry = Transaction(
        type=data['type'],
        amount=amount,
        description=data['description'] or f"Cash {data['type']}",
        balance_after=new_bal
    )
    
    db.session.add(new_entry)
    db.session.commit()
    return jsonify({"isOk": True})

if __name__ == '__main__':
    app.run(debug=True)