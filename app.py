from flask import Flask, request, jsonify
from blockchain import Blockchain

app = Flask(__name__)
chain = Blockchain(difficulty=3)  # increase for slower mining

# -------- Chain & Mining --------
@app.get('/chain')
def get_chain():
    return jsonify(chain.to_dict())

@app.post('/mine')
def mine_block():
    payload = request.get_json(silent=True) or {}
    miner = payload.get('miner')
    result = chain.mine(miner=miner)
    return jsonify(result), 200

# -------- Entities --------
@app.post('/patient/register')
def register_patient():
    data = request.get_json()
    name = data.get('name')
    dob = data.get('dob')
    if not name or not dob:
        return jsonify({'error': 'name and dob required'}), 400
    out = chain.register_patient(name, dob)
    return jsonify(out), 201

@app.post('/provider/register')
def register_provider():
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'name required'}), 400
    out = chain.register_provider(name)
    return jsonify(out), 201

@app.post('/insurer/register')
def register_insurer():
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'name required'}), 400
    out = chain.register_insurer(name)
    return jsonify(out), 201

@app.get('/entities')
def list_entities():
    return jsonify({
        'patients': chain.patients,
        'providers': chain.providers,
        'insurers': chain.insurers
    })

# -------- Claims --------
@app.post('/claim/submit')
def submit_claim():
    data = request.get_json()
    required = ['patient_id', 'provider_id', 'amount', 'details', 'diagnosis_code']
    missing = [k for k in required if k not in data]
    if missing:
        return jsonify({'error': f'missing fields: {", ".join(missing)}'}), 400
    try:
        out = chain.submit_claim(
            patient_id=data['patient_id'],
            provider_id=data['provider_id'],
            amount=float(data['amount']),
            details=data['details'],
            diagnosis_code=data['diagnosis_code'],
        )
        return jsonify(out), 201
    except AssertionError as e:
        return jsonify({'error': str(e)}), 400

@app.post('/claim/review')
def review_claim():
    data = request.get_json()
    required = ['claim_id', 'insurer_id', 'action']
    missing = [k for k in required if k not in data]
    if missing:
        return jsonify({'error': f'missing fields: {", ".join(missing)}'}), 400
    note = data.get('note', '')
    try:
        out = chain.review_claim(
            claim_id=data['claim_id'],
            insurer_id=data['insurer_id'],
            action=data['action'],
            note=note
        )
        return jsonify(out), 200
    except AssertionError as e:
        return jsonify({'error': str(e)}), 400

@app.get('/claims')
def list_claims():
    return jsonify(chain.claims)

if __name__ == '__main__':
    app.run(debug=True)
