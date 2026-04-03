from flask import Flask, jsonify, request
from flasgger import Swagger
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
swagger = Swagger(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///documents.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Document(db.Model):
    doc_id = db.Column(db.String(50), primary_key=True)
    case_id = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    type = db.Column(db.String(20))
    uploaded_by = db.Column(db.String(100))

    def to_dict(self):
        return {"doc_id": self.doc_id, "case_id": self.case_id, "title": self.title, "type": self.type, "uploaded_by": self.uploaded_by}

@app.route('/documents', methods=['GET'])
def get_documents():
    """
    Retrieve all document records from the database
    ---
    responses:
      200:
        description: A list of all uploaded documents
    """
    all_docs = Document.query.all()
    return jsonify({doc.doc_id: doc.to_dict() for doc in all_docs}), 200

@app.route('/documents', methods=['POST'])
def upload_document():
    """
    Upload a new document record to the database
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            doc_id:
              type: string
            case_id:
              type: string
            title:
              type: string
            type:
              type: string
            uploaded_by:
              type: string
    responses:
      201:
        description: Document record created successfully
    """
    data = request.get_json()
    if Document.query.get(data.get("doc_id")):
        return jsonify({"error": "Document ID already exists"}), 400

    new_doc = Document(doc_id=data.get("doc_id"), case_id=data.get("case_id"), title=data.get("title"), type=data.get("type"), uploaded_by=data.get("uploaded_by"))
    db.session.add(new_doc)
    db.session.commit()
    return jsonify({"message": "Document uploaded to database", "document": new_doc.to_dict()}), 201

@app.route('/documents/<doc_id>', methods=['GET'])
def get_single_document(doc_id):
    """
    Get a specific document by its ID
    ---
    parameters:
      - name: doc_id
        in: path
        type: string
        required: true
    responses:
      200:
        description: Document details
      404:
        description: Document not found
    """
    doc = Document.query.get(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404
    return jsonify(doc.to_dict()), 200

@app.route('/documents/<doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    """
    Delete a specific document record from the database
    ---
    parameters:
      - name: doc_id
        in: path
        type: string
        required: true
    responses:
      200:
        description: Document deleted successfully
      404:
        description: Document not found
    """
    doc = Document.query.get(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    db.session.delete(doc)
    db.session.commit()
    return jsonify({"message": f"Document {doc_id} deleted successfully from database"}), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(port=5003, debug=True)