from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import subprocess

app = Flask(__name__)
CORS(app)

# मोबाइल से आये गाने रखने के लिए फोल्डर
UPLOAD_FOLDER = '/tmp/uploads'
OUTPUT_FOLDER = '/tmp/output'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route('/', methods=['GET'])
def home():
    return "आपका सर्वर चालू है!"

@app.route('/separate', methods=['POST'])
def separate():
    if 'file' not in request.files:
        return jsonify({"error": "कोई फाइल नहीं मिली"}), 400
        
    file = request.files['file']
    input_path = os.path.join(UPLOAD_FOLDER, "song.mp3")
    file.save(input_path)
    
    # AI मॉडल (Spleeter) रन करना
    try:
        subprocess.run(["spleeter", "separate", "-p", "spleeter:2stems", "-o", OUTPUT_FOLDER, input_path], check=True)
    except Exception as e:
        return jsonify({"error": "Processing Error"}), 500
        
    # मोबाइल ऐप को वापस भेजने के लिए लिंक बनाना
    base_url = request.host_url.rstrip('/')
    return jsonify({
        "vocals_url": f"{base_url}/download/vocals",
        "music_url": f"{base_url}/download/music"
    })

@app.route('/download/<track>', methods=['GET'])
def download(track):
    # मोबाइल से प्ले बटन दबाने पर फाइल भेजना
    if track == 'vocals':
        path = os.path.join(OUTPUT_FOLDER, "song", "vocals.wav")
    else:
        path = os.path.join(OUTPUT_FOLDER, "song", "accompaniment.wav")
        
    if os.path.exists(path):
        return send_file(path)
    return jsonify({"error": "File not found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
