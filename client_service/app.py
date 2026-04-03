from flask import Flask, jsonify, request
from flasgger import Swagger
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
swagger = Swagger(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///clients.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Client(db.Model):
    client_id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    city = db.Column(db.String(50))

    def to_dict(self):
        return {"client_id": self.client_id, "name": self.name, "email": self.email, "phone": self.phone, "city": self.city}

@app.route('/clients', methods=['GET'])
def get_clients():
    """
    Retrieve all clients from the database
    ---
    responses:
      200:
        description: A list of all clients
    """
    all_clients = Client.query.all()
    return jsonify({client.client_id: client.to_dict() for client in all_clients}), 200

@app.route('/clients', methods=['POST'])
def add_client():
    """
    Register a new client into the database
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            client_id:
              type: string
            name:
              type: string
            email:
              type: string
            phone:
              type: string
            city:
              type: string
    responses:
      201:
        description: Client created successfully
    """
    data = request.get_json()
    if Client.query.get(data.get("client_id")):
        return jsonify({"error": "Client ID already exists"}), 400

    new_client = Client(client_id=data.get("client_id"), name=data.get("name"), email=data.get("email"), phone=data.get("phone"), city=data.get("city"))
    db.session.add(new_client)
    db.session.commit()
    return jsonify({"message": "Client added to database", "client": new_client.to_dict()}), 201

@app.route('/clients/<client_id>', methods=['GET'])
def get_single_client(client_id):
    """
    Get a specific client by ID from the database
    ---
    parameters:
      - name: client_id
        in: path
        type: string
        required: true
    responses:
      200:
        description: Client details
      404:
        description: Client not found
    """
    client = Client.query.get(client_id)
    if not client:
        return jsonify({"error": "Client not found"}), 404
    return jsonify(client.to_dict()), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(port=5001, debug=True)