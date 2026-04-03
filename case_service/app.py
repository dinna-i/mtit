from flask import Flask, jsonify, request
from flasgger import Swagger
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
swagger = Swagger(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cases.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Case(db.Model):
    case_id = db.Column(db.String(50), primary_key=True)
    client_id = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(50), default="Open")

    def to_dict(self):
        return {"case_id": self.case_id, "client_id": self.client_id, "title": self.title, "status": self.status}

@app.route('/cases', methods=['GET'])
def get_cases():
    """
    Retrieve all legal cases from the database
    ---
    responses:
      200:
        description: A list of all legal cases
    """
    all_cases = Case.query.all()
    return jsonify({case.case_id: case.to_dict() for case in all_cases}), 200

@app.route('/cases', methods=['POST'])
def create_case():
    """
    Create a new case in the database
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            case_id:
              type: string
            client_id:
              type: string
            title:
              type: string
    responses:
      201:
        description: Case created successfully
    """
    data = request.get_json()
    if Case.query.get(data.get("case_id")):
        return jsonify({"error": "Case ID already exists"}), 400

    new_case = Case(case_id=data.get("case_id"), client_id=data.get("client_id"), title=data.get("title"), status="Open")
    db.session.add(new_case)
    db.session.commit()
    return jsonify({"message": "Case created in database", "case": new_case.to_dict()}), 201

@app.route('/cases/<case_id>/status', methods=['PATCH'])
def update_case_status(case_id):
    """
    Update the status of a specific case
    ---
    parameters:
      - name: case_id
        in: path
        type: string
        required: true
    responses:
      200:
        description: Case status updated successfully
      404:
        description: Case not found
    """
    case = Case.query.get(case_id)
    if not case:
        return jsonify({"error": "Case not found"}), 404

    new_status = "Closed" if case.status == "Open" else "Open"
    case.status = new_status
    db.session.commit()
    return jsonify({"message": f"Case status updated to {new_status}", "case": case.to_dict()}), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(port=5002, debug=True)