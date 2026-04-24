from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

# 使用文件存储替代数据库
STORAGE_FILE = "data_store.json"

def load_data():
    """从文件加载数据"""
    if os.path.exists(STORAGE_FILE):
        with open(STORAGE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"submissions": {}, "next_id": 1}

def save_data(data):
    """保存数据到文件"""
    with open(STORAGE_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "Data Service is healthy", "port": 5001}), 200

@app.route('/submissions', methods=['POST'])
def create_submission():
    data = request.json
    
    db = load_data()
    submission_id = db["next_id"]
    
    db["submissions"][str(submission_id)] = {
        'id': submission_id,
        'title': data.get('title', ''),
        'description': data.get('description', ''),
        'image_filename': data.get('image_filename', ''),
        'status': 'PENDING',
        'note': 'Submission stored, waiting for processing',
        'created_at': '2024-01-01T00:00:00Z'  # 简化时间戳
    }
    
    db["next_id"] = submission_id + 1
    save_data(db)
    
    return jsonify({
        'id': submission_id,
        'status': 'PENDING',
        'message': 'Submission stored successfully'
    }), 201

@app.route('/submissions/<int:submission_id>', methods=['GET'])
def get_submission(submission_id):
    db = load_data()
    
    if str(submission_id) in db["submissions"]:
        return jsonify(db["submissions"][str(submission_id)]), 200
    return jsonify({'error': 'Submission not found'}), 404

@app.route('/submissions/<int:submission_id>', methods=['PUT'])
def update_submission(submission_id):
    data = request.json
    
    db = load_data()
    
    if str(submission_id) not in db["submissions"]:
        return jsonify({'error': 'Submission not found'}), 404
    
    db["submissions"][str(submission_id)]['status'] = data.get('status', 'PENDING')
    db["submissions"][str(submission_id)]['note'] = data.get('note', '')
    
    save_data(db)
    
    return jsonify({'message': 'Submission updated successfully'}), 200

if __name__ == '__main__':
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host='0.0.0.0', port=5001, debug=debug)
