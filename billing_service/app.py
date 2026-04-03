from flask import Flask, jsonify, request
from flasgger import Swagger
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
swagger = Swagger(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///invoices.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Invoice(db.Model):
    invoice_id = db.Column(db.String(50), primary_key=True)
    client_id = db.Column(db.String(50), nullable=False)
    case_id = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(50), default="Pending")
    description = db.Column(db.String(200))

    def to_dict(self):
        return {"invoice_id": self.invoice_id, "client_id": self.client_id, "case_id": self.case_id, "amount": self.amount, "status": self.status, "description": self.description}

@app.route('/invoices', methods=['GET'])
def get_invoices():
    """
    Retrieve all invoices from the database
    ---
    responses:
      200:
        description: A list of all generated invoices
    """
    all_invoices = Invoice.query.all()
    return jsonify({inv.invoice_id: inv.to_dict() for inv in all_invoices}), 200

@app.route('/invoices', methods=['POST'])
def create_invoice():
    """
    Generate a new invoice in the database
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            invoice_id:
              type: string
            client_id:
              type: string
            case_id:
              type: string
            amount:
              type: integer
            description:
              type: string
    responses:
      201:
        description: Invoice generated successfully
    """
    data = request.get_json()
    if Invoice.query.get(data.get("invoice_id")):
        return jsonify({"error": "Invoice ID already exists"}), 400

    new_invoice = Invoice(invoice_id=data.get("invoice_id"), client_id=data.get("client_id"), case_id=data.get("case_id"), amount=data.get("amount"), description=data.get("description"), status="Pending")
    db.session.add(new_invoice)
    db.session.commit()
    return jsonify({"message": "Invoice generated in database", "invoice": new_invoice.to_dict()}), 201

@app.route('/invoices/<invoice_id>', methods=['GET'])
def get_single_invoice(invoice_id):
    """
    Get a specific invoice by its ID
    ---
    parameters:
      - name: invoice_id
        in: path
        type: string
        required: true
    responses:
      200:
        description: Invoice details
      404:
        description: Invoice not found
    """
    invoice = Invoice.query.get(invoice_id)
    if not invoice:
        return jsonify({"error": "Invoice not found"}), 404
    return jsonify(invoice.to_dict()), 200

@app.route('/invoices/<invoice_id>/pay', methods=['PATCH'])
def mark_invoice_paid(invoice_id):
    """
    Mark a specific invoice as Paid in the database
    ---
    parameters:
      - name: invoice_id
        in: path
        type: string
        required: true
    responses:
      200:
        description: Invoice status updated to Paid
      404:
        description: Invoice not found
    """
    invoice = Invoice.query.get(invoice_id)
    if not invoice:
        return jsonify({"error": "Invoice not found"}), 404

    invoice.status = "Paid"
    db.session.commit()
    return jsonify({"message": f"Invoice {invoice_id} marked as Paid in database", "invoice": invoice.to_dict()}), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(port=5004, debug=True)