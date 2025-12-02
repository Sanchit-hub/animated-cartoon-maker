"""
Web interface for Cartoon Animator
"""
import os
import torch
from flask import Flask, render_template_string, request, send_file, jsonify
from werkzeug.utils import secure_filename
from cartoon_animator import cartoonify_and_animate

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'output'
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200MB max

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>🎭 Cartoon Animator</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        .header h1 {
            font-size: 3em;
            margin-bottom: 10px;
        }
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        .content {
            padding: 40px;
        }
        .upload-section {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
        }
        .upload-section h3 {
            color: #333;
            margin-bottom: 20px;
            font-size: 1.5em;
        }
        .file-input-wrapper {
            margin: 20px 0;
        }
        .file-input-wrapper label {
            display: block;
            color: #666;
            margin-bottom: 8px;
            font-weight: 500;
        }
        input[type="file"] {
            width: 100%;
            padding: 12px;
            border: 2px dashed #667eea;
            border-radius: 10px;
            background: white;
            cursor: pointer;
            transition: all 0.3s;
        }
        input[type="file"]:hover {
            border-color: #764ba2;
            background: #f8f9fa;
        }
        .method-selector {
            margin: 20px 0;
        }
        .method-selector label {
            display: block;
            color: #666;
            margin-bottom: 8px;
            font-weight: 500;
        }
        select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            background: white;
            font-size: 1em;
            cursor: pointer;
        }
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 40px;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-size: 1.1em;
            font-weight: 600;
            width: 100%;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
        }
        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        #status {
            margin: 20px 0;
            padding: 15px;
            border-radius: 10px;
            display: none;
        }
        .success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .info {
            background: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }
        .progress {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }
        #result {
            margin-top: 30px;
        }
        video {
            width: 100%;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin: 20px 0;
        }
        .download-btn {
            display: inline-block;
            background: #28a745;
            color: white;
            padding: 12px 30px;
            border-radius: 10px;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s;
        }
        .download-btn:hover {
            background: #218838;
            transform: translateY(-2px);
        }
        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }
        .feature {
            text-align: center;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
        }
        .feature-icon {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .feature h4 {
            color: #333;
            margin-bottom: 5px;
        }
        .feature p {
            color: #666;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎭 Cartoon Animator</h1>
            <p>Transform photos into animated talking cartoons!</p>
        </div>
        
        <div class="content">
            <div class="features">
                <div class="feature">
                    <div class="feature-icon">🎨</div>
                    <h4>Cartoonify</h4>
                    <p>Convert to cartoon style</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🎬</div>
                    <h4>Animate</h4>
                    <p>Bring it to life</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🔊</div>
                    <h4>Add Audio</h4>
                    <p>Sync with video audio</p>
                </div>
            </div>
            
            <div class="upload-section">
                <h3>Upload Your Files</h3>
                <form id="uploadForm" enctype="multipart/form-data">
                    <div class="file-input-wrapper">
                        <label>📷 Source Image (JPG/PNG):</label>
                        <input type="file" name="source" accept="image/*" required>
                    </div>
                    <div class="file-input-wrapper">
                        <label>🎥 Driving Video (MP4/AVI with audio):</label>
                        <input type="file" name="driving" accept="video/*" required>
                    </div>
                    <div class="method-selector">
                        <label>🎨 Cartoon Style:</label>
                        <select name="method">
                            <option value="advanced">Advanced (Recommended)</option>
                            <option value="bilateral">Bilateral Filter</option>
                            <option value="pencil">Pencil Sketch</option>
                            <option value="stylization">Stylization</option>
                        </select>
                    </div>
                    <button type="submit" id="submitBtn">🚀 Create Animated Cartoon</button>
                </form>
            </div>
            
            <div id="status"></div>
            <div id="result"></div>
        </div>
    </div>
    
    <script>
        document.getElementById('uploadForm').onsubmit = async (e) => {
            e.preventDefault();
            
            const status = document.getElementById('status');
            const result = document.getElementById('result');
            const submitBtn = document.getElementById('submitBtn');
            
            status.style.display = 'block';
            status.className = 'progress';
            status.textContent = '🎨 Processing... This may take several minutes. Please wait!';
            result.innerHTML = '';
            submitBtn.disabled = true;
            
            const formData = new FormData(e.target);
            
            try {
                const response = await fetch('/animate', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                if (data.success) {
                    status.className = 'success';
                    status.textContent = '✅ Animation created successfully!';
                    result.innerHTML = `
                        <h3>🎉 Your Animated Cartoon is Ready!</h3>
                        <video controls autoplay loop>
                            <source src="${data.output}" type="video/mp4">
                        </video>
                        <br>
                        <a href="${data.output}" download class="download-btn">⬇️ Download Video</a>
                        ${data.cartoon ? `<br><br><a href="${data.cartoon}" download class="download-btn">⬇️ Download Cartoon Image</a>` : ''}
                    `;
                } else {
                    status.className = 'error';
                    status.textContent = '❌ Error: ' + data.error;
                }
            } catch (error) {
                status.className = 'error';
                status.textContent = '❌ Error: ' + error.message;
            } finally {
                submitBtn.disabled = false;
            }
        };
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/animate', methods=['POST'])
def animate():
    try:
        if 'source' not in request.files or 'driving' not in request.files:
            return jsonify({'success': False, 'error': 'Missing files'})
        
        source_file = request.files['source']
        driving_file = request.files['driving']
        method = request.form.get('method', 'advanced')
        
        if source_file.filename == '' or driving_file.filename == '':
            return jsonify({'success': False, 'error': 'No files selected'})
        
        # Save uploaded files
        source_filename = secure_filename(source_file.filename)
        driving_filename = secure_filename(driving_file.filename)
        
        source_path = os.path.join(app.config['UPLOAD_FOLDER'], source_filename)
        driving_path = os.path.join(app.config['UPLOAD_FOLDER'], driving_filename)
        
        source_file.save(source_path)
        driving_file.save(driving_path)
        
        # Generate output filename
        output_filename = f"animated_{os.path.splitext(source_filename)[0]}.mp4"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        
        # Run pipeline
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        cartoonify_and_animate(source_path, driving_path, output_path, 
                              cartoon_method=method, device=device)
        
        # Check for cartoon image
        cartoon_filename = output_filename.replace('.mp4', '_cartoon.png')
        cartoon_path = os.path.join(app.config['OUTPUT_FOLDER'], cartoon_filename)
        
        return jsonify({
            'success': True,
            'output': f'/output/{output_filename}',
            'cartoon': f'/output/{cartoon_filename}' if os.path.exists(cartoon_path) else None
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


@app.route('/output/<filename>')
def output_file(filename):
    return send_file(os.path.join(app.config['OUTPUT_FOLDER'], filename))


if __name__ == '__main__':
    print("=" * 60)
    print("🎭 CARTOON ANIMATOR WEB INTERFACE")
    print("=" * 60)
    print("\nStarting server...")
    print("Open http://localhost:5000 in your browser")
    print("\nFeatures:")
    print("  ✓ Cartoonify images")
    print("  ✓ Animate with motion from video")
    print("  ✓ Sync audio from reference video")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
