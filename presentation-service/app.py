from flask import Flask, request, jsonify, render_template_string
import requests
import os

app = Flask(__name__)
WORKFLOW_SERVICE_URL = os.environ.get("WORKFLOW_SERVICE_URL", "http://localhost:5002")
DATA_SERVICE_URL = os.environ.get("DATA_SERVICE_URL", "http://localhost:5001")

HTML_TEMPLATE = '''<!DOCTYPE html>
<html>
<head>
    <title>Creator Cloud Studio - Mini Project</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; max-width: 600px; margin: 0 auto; }
        h1 { color: #333; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, textarea { 
            width: 100%; 
            padding: 8px; 
            margin-top: 5px; 
            border: 1px solid #ddd; 
            border-radius: 4px; 
            box-sizing: border-box;
        }
        button { 
            padding: 10px 20px; 
            background: #0066cc; 
            color: white; 
            border: none; 
            border-radius: 4px; 
            cursor: pointer; 
            font-size: 16px;
        }
        button:hover { background: #0052a3; }
        .result { 
            margin-top: 20px; 
            padding: 15px; 
            background: #f5f5f5; 
            border-radius: 5px; 
            border-left: 4px solid #0066cc;
        }
        .ready { color: green; font-weight: bold; }
        .revision { color: orange; font-weight: bold; }
        .incomplete { color: red; font-weight: bold; }
        .pending { color: blue; font-weight: bold; }
    </style>
</head>
<body>
    <h1>Creator Cloud Studio</h1>
    <p>Submit your event poster for validation</p>
    
    <form id="posterForm">
        <div class="form-group">
            <label>Poster Title *</label>
            <input type="text" name="title" required placeholder="Enter poster title">
        </div>
        <div class="form-group">
            <label>Description * (min 30 characters)</label>
            <textarea name="description" rows="4" required placeholder="Enter description (minimum 30 characters)"></textarea>
        </div>
        <div class="form-group">
            <label>Image Filename * (e.g., poster.jpg)</label>
            <input type="text" name="image_filename" required placeholder="e.g., poster.jpg, event.png">
        </div>
        <button type="submit">Submit Poster</button>
    </form>
    
    <div id="result" class="result"></div>
    
    <script>
    document.getElementById("posterForm").onsubmit = async function(e) {
        e.preventDefault();
        console.log("Form submitted");
        
        const form = e.target;
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        
        const resultDiv = document.getElementById("result");
        resultDiv.innerHTML = "<p>Submitting...</p>";
        
        try {
            const response = await fetch("/submit", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(data)
            });
            
            console.log("Response status:", response.status);
            
            const result = await response.json();
            console.log("Response data:", result);
            
            if (response.ok) {
                resultDiv.innerHTML = 
                    "<h3>✓ Submission Received</h3>" +
                    "<p><strong>Submission ID:</strong> " + result.id + "</p>" +
                    "<p>" + result.message + "</p>" +
                    "<p><strong>Status:</strong> " + (result.final_status || result.status || "Processing") + "</p>" +
                    '<button onclick="checkStatus(' + result.id + ')">Check Detailed Status</button>' +
                    '<div id="status-' + result.id + '"></div>';
            } else {
                resultDiv.innerHTML = '<p style="color: red;"><strong>✗ Error:</strong> ' + (result.error || "Unknown error") + '</p>';
            }
        } catch (error) {
            console.error("Fetch error:", error);
            resultDiv.innerHTML = '<p style="color: red;"><strong>✗ Network error:</strong> ' + error.message + '</p>';
        }
    };
    
    async function checkStatus(submissionId) {
        console.log("Checking status for:", submissionId);
        
        try {
            const response = await fetch("/status/" + submissionId);
            const data = await response.json();
            
            const statusDiv = document.getElementById("status-" + submissionId);
            let statusClass = "pending";
            if (data.status === "READY") statusClass = "ready";
            if (data.status === "NEEDS REVISION") statusClass = "revision";
            if (data.status === "INCOMPLETE") statusClass = "incomplete";
            
            statusDiv.innerHTML = 
                '<p><strong>Status:</strong> <span class="' + statusClass + '">' + data.status + '</span></p>' +
                '<p><strong>Note:</strong> ' + (data.note || "No additional information") + '</p>';
        } catch (error) {
            console.error("Status check error:", error);
            const statusDiv = document.getElementById("status-" + submissionId);
            statusDiv.innerHTML = '<p style="color: red;">Failed to check status</p>';
        }
    }
    </script>
</body>
</html>'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "Presentation Service is healthy", "port": 5000}), 200

@app.route('/submit', methods=['POST'])
def submit():
    try:
        response = requests.post(
            f'{WORKFLOW_SERVICE_URL}/process',
            json=request.json,
            timeout=10
        )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Service unavailable: {str(e)}'}), 502

@app.route('/status/<int:submission_id>', methods=['GET'])
def status(submission_id):
    try:
        response = requests.get(
            f'{WORKFLOW_SERVICE_URL}/submissions/{submission_id}/status',
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Service unavailable: {str(e)}'}), 502

if __name__ == '__main__':
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host='0.0.0.0', port=5000, debug=debug)
