from flask import Flask, request, jsonify
import requests
import json
import os

app = Flask(__name__)
DATA_SERVICE_URL = os.environ.get("DATA_SERVICE_URL", "http://localhost:5001")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "Workflow Service is healthy", "port": 5002}), 200

@app.route('/process', methods=['POST'])
def process_submission():
    data = request.json
    
    try:
        # 1. 创建记录
        response = requests.post(
            f'{DATA_SERVICE_URL}/submissions',
            json=data,
            timeout=5
        )
        
        if response.status_code != 201:
            return jsonify({'error': 'Failed to create submission record'}), 500
        
        result = response.json()
        submission_id = result['id']
        
        # 2. 模拟触发 Serverless 函数
        print(f"[Workflow Service] 触发无服务器函数处理提交 {submission_id}")
        
        # 模拟 Submission Event Function
        event_result = {
            'submission_id': submission_id,
            'event_processed': True
        }
        
        # 模拟 Processing Function
        processing_result = {
            'submission_id': submission_id,
            'status': 'PENDING',
            'note': 'Processing in background'
        }
        
        # 模拟自动处理（根据规则）
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        image_filename = data.get('image_filename', '').strip()
        
        if not title or not description or not image_filename:
            final_status = 'INCOMPLETE'
            final_note = 'One or more required fields are missing'
        elif len(description) < 30:
            final_status = 'NEEDS REVISION'
            final_note = 'Description must be at least 30 characters long'
        elif not image_filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            final_status = 'NEEDS REVISION'
            final_note = 'Image filename must end with .jpg, .jpeg, or .png'
        else:
            final_status = 'READY'
            final_note = 'All checks passed. The poster is ready for use.'
        
        # 模拟 Result Update Function
        update_data = {
            'status': final_status,
            'note': final_note
        }
        
        update_response = requests.put(
            f'{DATA_SERVICE_URL}/submissions/{submission_id}',
            json=update_data,
            timeout=5
        )
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Data Service error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Processing error: {str(e)}'}), 500
    
    return jsonify({
        'id': submission_id,
        'message': 'Workflow completed. Submission processed.',
        'status': 'PROCESSED',
        'final_status': final_status if 'final_status' in locals() else 'UNKNOWN',
        'check_url': f'http://localhost:5000/status/{submission_id}'
    }), 202

@app.route('/submissions/<int:submission_id>/status', methods=['GET'])
def check_status(submission_id):
    try:
        response = requests.get(
            f'{DATA_SERVICE_URL}/submissions/{submission_id}',
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            return jsonify({
                'id': submission_id,
                'status': data.get('status'),
                'note': data.get('note')
            })
        else:
            return jsonify({'error': 'Failed to get status'}), 500
            
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Data Service error: {str(e)}'}), 500

if __name__ == '__main__':
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host='0.0.0.0', port=5002, debug=debug)
