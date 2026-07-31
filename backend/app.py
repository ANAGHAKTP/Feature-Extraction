import sys
import os
import cv2
import numpy as np
import base64
from flask import Flask, request, jsonify
from flask_cors import CORS

# Add parent directory to path to import main.py
from main import preprocess_image, extract_edges, detect_contours

app = Flask(__name__)
CORS(app)

MAX_FILE_SIZE = 16 * 1024 * 1024  # 16 MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
ALLOWED_MIMETYPES = {'image/png', 'image/jpeg', 'image/webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def encode_image(image):
    """Encode image to base64 string."""
    _, buffer = cv2.imencode('.png', image)
    return base64.b64encode(buffer).decode('utf-8')

@app.route('/process', methods=['POST'])
def process_image():
    if request.content_length is not None and request.content_length > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large'}), 413

    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400

    if file.mimetype not in ALLOWED_MIMETYPES:
        return jsonify({'error': 'Mimetype not allowed'}), 415

    # Read image from file
    file_content = file.read(MAX_FILE_SIZE + 1)
    if len(file_content) > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large'}), 413

    file_bytes = np.frombuffer(file_content, np.uint8)
    original_image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if original_image is None:
        return jsonify({'error': 'Invalid image'}), 400

    try:
        # Process image
        preprocessed_image = preprocess_image(original_image)
        edges = extract_edges(preprocessed_image)
        contours = detect_contours(edges)

        # Create contour image
        contour_image = np.zeros_like(original_image)
        cv2.drawContours(contour_image, contours, -1, (0, 255, 0), 2)

        # Convert to base64
        original_b64 = encode_image(original_image)
        edges_b64 = encode_image(edges)
        contours_b64 = encode_image(contour_image)

        return jsonify({
            'original': f"data:image/png;base64,{original_b64}",
            'edges': f"data:image/png;base64,{edges_b64}",
            'contours': f"data:image/png;base64,{contours_b64}"
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
