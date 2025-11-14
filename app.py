import yt_dlp
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os

# Initialize Flask app
app = Flask(__name__, static_folder='.')
CORS(app)

# Updated yt-dlp options
YDL_OPTIONS = {
    'format': 'best[ext=mp4]/best',
    'noplaylist': True,
    'quiet': True,
    'no_warnings': False,
    'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
}

# Serve the HTML file at the root URL
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/get_video_info', methods=['POST'])
def get_video_info():
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({'error': 'Missing "url" in request body'}), 400

    video_url = data['url']

    try:
        with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
            info = ydl.extract_info(video_url, download=False)
            
            download_url = None
            
            if 'url' in info:
                download_url = info['url']
            elif 'formats' in info and len(info['formats']) > 0:
                for fmt in reversed(info['formats']):
                    if fmt.get('url'):
                        download_url = fmt['url']
                        break
            elif 'requested_formats' in info and len(info['requested_formats']) > 0:
                download_url = info['requested_formats'][0].get('url')
            
            video_title = info.get('title', 'No title')

            if download_url:
                return jsonify({
                    'success': True,
                    'title': video_title,
                    'download_url': download_url
                })
            else:
                return jsonify({'error': 'Could not find a downloadable URL'}), 500

    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

# For PythonAnywhere, we don't need the if __name__ block
# as it will be run via WSGI
