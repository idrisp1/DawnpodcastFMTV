from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
import os
import json
from datetime import datetime
from uuid import uuid4
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

app = Flask(__name__)
app.secret_key = 'dawn-resilience-podcast-secret-key-2025'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS

load_dotenv(override=True)

# Initialize SocketIO for WebRTC signaling and live streaming
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading', manage_session=False)

# Ensure upload directories exist
os.makedirs('static/uploads/podcasts', exist_ok=True)
os.makedirs('static/uploads/wallpapers', exist_ok=True)
os.makedirs('static/uploads/profile', exist_ok=True)

# Data storage (in production, use a database)
DATA_FILE = 'data.json'

# Live streaming state (in-memory, use Redis in production)
live_streams = {}
# Format: {'host_id': {'is_live': True, 'stream_type': 'video/audio', 'title': 'Stream Title', 'viewers': 0, 'started_at': timestamp, 'likes': 0, 'loves': 0, 'comments': []}}

# Active comments storage
live_comments = {}
# Format: {'host_id': [{'id': 1, 'username': 'Guest123', 'message': 'Hello', 'timestamp': 'ISO time', 'hidden': False, 'replies': [], 'likes': 0}]}

# Hidden comments tracking (only visible to host)
hidden_comments = {}
# Format: {'host_id': [comment_id1, comment_id2, ...]}

# Host/guest coordination
host_socket_map = {}
socket_host_lookup = {}
join_requests = {}
guest_stage_sessions = {}


def end_guest_stage_session(host_id, reason='ended'):
    session_info = guest_stage_sessions.pop(host_id, None)
    if session_info:
        guest_sid = session_info.get('guest_sid')
        if guest_sid:
            socketio.emit('guest_stage_ended', {'reason': reason}, to=guest_sid)
        host_socket = host_socket_map.get(host_id)
        if host_socket:
            socketio.emit('stage_guest_left', {'reason': reason}, to=host_socket)

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
    else:
        data = {
        'podcasts': [],
        'host_info': {
            'username': '',
            'password': '',
            'profile_pic': '',
            'about': 'Welcome to Dawn\'s Resilience Podcast - A journey of strength, hope, and transformation.',
            'contact': 'Email: dawn@resilience.com | Phone: (555) 123-4567'
        },
        'settings': {
            'global_wallpaper': '',
            'welcome_message': '🌅 Welcome to Dawn\'s Resilience - Where stories inspire strength!'
        },
        'notifications': [],
        'followers': []
    }
    if 'followers' not in data:
        data['followers'] = []
    return data

def get_host_credentials(data=None):
    if data is None:
        data = load_data()
    username = os.environ.get('USERNAME') or data['host_info'].get('username', '')
    password = os.environ.get('PASSWORD') or data['host_info'].get('password', '')
    return username, password

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/')
def index():
    return render_template('guest.html')

@app.route('/auth/host', methods=['POST'])
def authenticate_host():
    payload = request.get_json(silent=True) or request.form or {}
    username = payload.get('username')
    password = payload.get('password')
    expected_username, expected_password = get_host_credentials()
    if not expected_username or not expected_password:
        return jsonify({'success': False, 'error': 'Host credentials are not configured.'}), 500

    if username == expected_username and password == expected_password:
        session.clear()
        session['is_host'] = True
        session['username'] = username
        session['session_id'] = session.get('session_id') or str(uuid4())
        session.modified = True
        return jsonify({'success': True, 'redirect': url_for('host_dashboard')})

    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401

@app.route('/host-dashboard')
def host_dashboard():
    if not session.get('is_host'):
        return redirect(url_for('index'))
    return render_template('host.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/api/podcasts', methods=['GET'])
def get_podcasts():
    data = load_data()
    # Return latest 100 podcasts
    podcasts = sorted(data['podcasts'], key=lambda x: x.get('upload_date', ''), reverse=True)[:100]
    return jsonify(podcasts)

@app.route('/api/settings', methods=['GET'])
def get_settings():
    data = load_data()
    return jsonify({
        'welcome_message': data['settings']['welcome_message'],
        'global_wallpaper': data['settings']['global_wallpaper'],
        'about': data['host_info']['about'],
        'contact': data['host_info']['contact']
    })

@app.route('/api/upload-podcast', methods=['POST'])
def upload_podcast():
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = load_data()
    
    podcast_data = {
        'id': len(data['podcasts']) + 1,
        'title': request.form.get('title'),
        'description': request.form.get('description', ''),
        'type': request.form.get('type'),  # 'audio', 'video', 'youtube'
        'url': request.form.get('url', ''),
        'upload_date': datetime.now().isoformat(),
        'likes': 0,
        'downloads': 0,
        'plays': 0
    }
    
    # Handle file upload
    if 'file' in request.files:
        file = request.files['file']
        if file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'podcasts', filename)
            file.save(filepath)
            podcast_data['url'] = f'/static/uploads/podcasts/{filename}'
    
    data['podcasts'].append(podcast_data)
    
    # Add notification
    data['notifications'].append({
        'id': len(data['notifications']) + 1,
        'message': f'New podcast uploaded: {podcast_data["title"]}',
        'date': datetime.now().isoformat()
    })
    
    save_data(data)
    return jsonify({'success': True, 'podcast': podcast_data})

@app.route('/api/update-settings', methods=['POST'])
def update_settings():
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = load_data()
    settings = request.json
    
    if 'welcome_message' in settings:
        data['settings']['welcome_message'] = settings['welcome_message']
    if 'about' in settings:
        data['host_info']['about'] = settings['about']
    if 'contact' in settings:
        data['host_info']['contact'] = settings['contact']
    
    save_data(data)
    return jsonify({'success': True})

@app.route('/api/upload-wallpaper', methods=['POST'])
def upload_wallpaper():
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400
    
    file = request.files['file']
    if file.filename:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'wallpapers', filename)
        file.save(filepath)
        
        data = load_data()
        data['settings']['global_wallpaper'] = f'/static/uploads/wallpapers/{filename}'
        save_data(data)
        
        return jsonify({'success': True, 'url': data['settings']['global_wallpaper']})
    
    return jsonify({'error': 'Invalid file'}), 400

@app.route('/api/delete-wallpaper', methods=['POST'])
def delete_wallpaper():
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = load_data()
    old_wallpaper = data['settings'].get('global_wallpaper', '')
    
    # Remove wallpaper from settings
    data['settings']['global_wallpaper'] = ''
    save_data(data)
    
    # Optionally delete the file from disk
    if old_wallpaper and old_wallpaper.startswith('/static/uploads/wallpapers/'):
        try:
            file_path = old_wallpaper.replace('/static/', 'static/')
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error deleting wallpaper file: {e}")
    
    return jsonify({'success': True})

@app.route('/api/podcast-action', methods=['POST'])
def podcast_action():
    data = load_data()
    action_data = request.json
    podcast_id = action_data.get('podcast_id')
    action = action_data.get('action')
    
    for podcast in data['podcasts']:
        if podcast['id'] == podcast_id:
            if action == 'like':
                podcast['likes'] = podcast.get('likes', 0) + 1
            elif action == 'play':
                podcast['plays'] = podcast.get('plays', 0) + 1
            elif action == 'download':
                podcast['downloads'] = podcast.get('downloads', 0) + 1
            break
    
    save_data(data)
    return jsonify({'success': True})

@app.route('/api/delete-podcast', methods=['POST'])
def delete_podcast():
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = load_data()
    podcast_id = request.json.get('podcast_id')
    
    data['podcasts'] = [p for p in data['podcasts'] if p['id'] != podcast_id]
    save_data(data)
    
    return jsonify({'success': True})

@app.route('/api/notifications', methods=['GET'])
def get_notifications():
    data = load_data()
    # Return latest 10 notifications
    notifications = sorted(data['notifications'], key=lambda x: x.get('date', ''), reverse=True)[:10]
    return jsonify(notifications)

@app.route('/api/followers', methods=['GET'])
def get_followers():
    data = load_data()
    followers = data.get('followers', [])
    return jsonify({'count': len(followers), 'followers': followers})

@app.route('/api/follower-status/<follower_id>', methods=['GET'])
def follower_status(follower_id):
    data = load_data()
    followers = data.get('followers', [])
    is_following = any(f.get('id') == follower_id for f in followers)
    return jsonify({'is_following': is_following, 'count': len(followers)})

@app.route('/api/follow', methods=['POST'])
def follow_host():
    payload = request.json or {}
    follower_id = payload.get('id')
    name = payload.get('name')
    if not follower_id or not name:
        return jsonify({'error': 'Invalid follower data'}), 400
    data = load_data()
    followers = data.get('followers', [])
    if not any(f.get('id') == follower_id for f in followers):
        followers.append({
            'id': follower_id,
            'name': name,
            'since': datetime.now().isoformat()
        })
        data['followers'] = followers
        save_data(data)
    return jsonify({'count': len(followers), 'followers': followers})

@app.route('/api/unfollow', methods=['POST'])
def unfollow_host():
    payload = request.json or {}
    follower_id = payload.get('id')
    if not follower_id:
        return jsonify({'error': 'Invalid follower data'}), 400
    data = load_data()
    followers = data.get('followers', [])
    before = len(followers)
    followers = [f for f in followers if f.get('id') != follower_id]
    if len(followers) != before:
        data['followers'] = followers
        save_data(data)
    return jsonify({'count': len(followers), 'followers': followers})

@app.route('/api/remove-follower', methods=['POST'])
def remove_follower():
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    payload = request.json or {}
    follower_id = payload.get('id')
    if not follower_id:
        return jsonify({'error': 'Invalid follower data'}), 400
    data = load_data()
    followers = data.get('followers', [])
    followers = [f for f in followers if f.get('id') != follower_id]
    data['followers'] = followers
    save_data(data)
    return jsonify({'count': len(followers), 'followers': followers})

@app.route('/api/live-streams', methods=['GET'])
def get_live_streams():
    """Get all currently active live streams"""
    active_streams = []
    for host_id, stream_info in live_streams.items():
        if stream_info.get('is_live'):
            active_streams.append({
                'host_id': host_id,
                'title': stream_info.get('title', 'Untitled Stream'),
                'stream_type': stream_info.get('stream_type', 'video'),
                'viewers': stream_info.get('viewers', 0),
                'started_at': stream_info.get('started_at')
            })
    return jsonify(active_streams)

@app.route('/api/start-stream', methods=['POST'])
def start_stream():
    """Host initiates a live stream"""
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    stream_title = data.get('title', 'Live Stream')
    stream_type = data.get('stream_type', 'video')  # 'video' or 'audio'
    
    host_id = 'host_' + session.get('session_id', 'default')
    
    live_streams[host_id] = {
        'is_live': True,
        'title': stream_title,
        'stream_type': stream_type,
        'viewers': 0,
        'started_at': datetime.now().isoformat(),
        'likes': 0,
        'loves': 0
    }
    
    # Initialize comments for this stream
    live_comments[host_id] = []
    
    # Notify all guests that host went live
    socketio.emit('host_went_live', {
        'host_id': host_id,
        'title': stream_title,
        'stream_type': stream_type
    }, namespace='/')
    
    return jsonify({'success': True, 'host_id': host_id})

@app.route('/api/stop-stream', methods=['POST'])
def stop_stream():
    """Host stops their live stream"""
    if not session.get('is_host'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    host_id = 'host_' + session.get('session_id', 'default')
    
    if host_id in live_streams:
        live_streams[host_id]['is_live'] = False
        
        # Notify all guests that stream ended
        socketio.emit('host_went_offline', {'host_id': host_id}, namespace='/')
        end_guest_stage_session(host_id, reason='host_ended_stream')
    
    return jsonify({'success': True})

# WebRTC Signaling via WebSocket
@socketio.on('connect')
def handle_connect():
    """Client connected to WebSocket"""
    print(f'Client connected: {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    """Client disconnected from WebSocket"""
    print(f'Client disconnected: {request.sid}')

    host_id = socket_host_lookup.pop(request.sid, None)
    if host_id:
        host_socket_map.pop(host_id, None)
        end_guest_stage_session(host_id, reason='host_disconnected')

    for tracked_host_id, session_info in list(guest_stage_sessions.items()):
        if session_info.get('guest_sid') == request.sid:
            end_guest_stage_session(tracked_host_id, reason='guest_disconnected')
    
    # If a host disconnects, end their stream
    for host_id, stream_info in list(live_streams.items()):
        if stream_info.get('socket_id') == request.sid and stream_info.get('is_live'):
            live_streams[host_id]['is_live'] = False
            socketio.emit('host_went_offline', {'host_id': host_id})

@socketio.on('join_stream')
def handle_join_stream(data):
    """Guest joins a live stream room"""
    host_id = data.get('host_id')
    if host_id and host_id in live_streams:
        join_room(host_id)
        live_streams[host_id]['viewers'] = live_streams[host_id].get('viewers', 0) + 1
        
        # Notify host of new viewer
        emit('viewer_joined', {'viewers': live_streams[host_id]['viewers']}, room=host_id)
        
        # Send current stream info to the new viewer
        emit('stream_info', live_streams[host_id])

@socketio.on('leave_stream')
def handle_leave_stream(data):
    """Guest leaves a live stream room"""
    host_id = data.get('host_id')
    if host_id and host_id in live_streams:
        leave_room(host_id)
        live_streams[host_id]['viewers'] = max(0, live_streams[host_id].get('viewers', 1) - 1)
        
        # Notify host of viewer leaving
        emit('viewer_left', {'viewers': live_streams[host_id]['viewers']}, room=host_id)


@socketio.on('host_register')
def handle_host_register(data):
    host_id = data.get('host_id')
    if not host_id:
        return
    join_room(host_id)
    host_socket_map[host_id] = request.sid
    socket_host_lookup[request.sid] = host_id
    if host_id in live_streams:
        live_streams[host_id]['socket_id'] = request.sid


@socketio.on('request_live_join')
def handle_request_live_join(data):
    host_id = data.get('host_id')
    guest_name = data.get('guest_name', 'Guest')
    if not host_id:
        emit('live_join_response', {'accepted': False, 'reason': 'host_unavailable'})
        return
    stream = live_streams.get(host_id)
    if not stream or not stream.get('is_live'):
        emit('live_join_response', {'accepted': False, 'reason': 'host_offline'})
        return
    if guest_stage_sessions.get(host_id):
        emit('live_join_response', {'accepted': False, 'reason': 'busy'})
        return
    host_socket = host_socket_map.get(host_id)
    if not host_socket:
        emit('live_join_response', {'accepted': False, 'reason': 'host_unavailable'})
        return
    request_id = str(uuid4())
    join_requests[request_id] = {
        'host_id': host_id,
        'guest_sid': request.sid,
        'guest_name': guest_name,
        'host_socket': host_socket,
        'status': 'pending'
    }
    expires_in = 8
    socketio.emit('incoming_join_request', {
        'request_id': request_id,
        'guest_name': guest_name,
        'expires_in': expires_in * 1000
    }, to=host_socket)
    emit('join_request_pending', {'request_id': request_id, 'expires_in': expires_in * 1000})

    def expire_request(req_id):
        socketio.sleep(expires_in)
        req = join_requests.get(req_id)
        if req and req.get('status') == 'pending':
            join_requests.pop(req_id, None)
            socketio.emit('join_request_closed', {'request_id': req_id, 'reason': 'expired'}, to=req['host_socket'])
            socketio.emit('live_join_response', {'accepted': False, 'reason': 'expired'}, to=req['guest_sid'])

    socketio.start_background_task(expire_request, request_id)


@socketio.on('respond_live_join')
def handle_respond_live_join(data):
    request_id = data.get('request_id')
    accepted = data.get('accepted', False)
    req = join_requests.get(request_id)
    host_id = socket_host_lookup.get(request.sid)
    if not req or not host_id or host_id != req.get('host_id'):
        return
    join_requests.pop(request_id, None)
    guest_sid = req.get('guest_sid')
    guest_name = req.get('guest_name')
    if accepted:
        if guest_stage_sessions.get(host_id):
            socketio.emit('live_join_response', {'accepted': False, 'reason': 'busy'}, to=guest_sid)
        else:
            guest_stage_sessions[host_id] = {
                'guest_sid': guest_sid,
                'guest_name': guest_name
            }
            socketio.emit('live_join_response', {'accepted': True, 'host_id': host_id}, to=guest_sid)
            socketio.emit('stage_guest_status', {'guest_name': guest_name}, to=request.sid)
    else:
        socketio.emit('live_join_response', {'accepted': False, 'reason': 'declined'}, to=guest_sid)
    socketio.emit('join_request_closed', {'request_id': request_id, 'reason': 'handled'}, to=request.sid)


@socketio.on('guest_stage_offer')
def relay_guest_stage_offer(data):
    host_id = data.get('host_id')
    offer = data.get('offer')
    session_info = guest_stage_sessions.get(host_id)
    host_socket = host_socket_map.get(host_id)
    if not session_info or session_info.get('guest_sid') != request.sid or not host_socket:
        return
    socketio.emit('guest_stage_offer', {
        'offer': offer,
        'guest_sid': request.sid,
        'guest_name': session_info.get('guest_name')
    }, to=host_socket)


@socketio.on('guest_stage_ice_candidate')
def relay_guest_stage_candidate(data):
    host_id = data.get('host_id')
    candidate = data.get('candidate')
    session_info = guest_stage_sessions.get(host_id)
    host_socket = host_socket_map.get(host_id)
    if not candidate or not session_info or session_info.get('guest_sid') != request.sid or not host_socket:
        return
    socketio.emit('guest_stage_ice_candidate', {'candidate': candidate}, to=host_socket)


@socketio.on('host_stage_ice_candidate')
def relay_host_stage_candidate(data):
    host_id = socket_host_lookup.get(request.sid)
    candidate = data.get('candidate')
    session_info = guest_stage_sessions.get(host_id)
    if not host_id or not candidate or not session_info:
        return
    socketio.emit('host_stage_ice_candidate', {'candidate': candidate}, to=session_info.get('guest_sid'))


@socketio.on('guest_stage_answer')
def relay_guest_stage_answer(data):
    host_id = socket_host_lookup.get(request.sid)
    answer = data.get('answer')
    session_info = guest_stage_sessions.get(host_id)
    if not host_id or not answer or not session_info:
        return
    socketio.emit('guest_stage_answer', {'answer': answer}, to=session_info.get('guest_sid'))


@socketio.on('guest_leave_stage')
def handle_guest_leave_stage(data):
    host_id = data.get('host_id')
    session_info = guest_stage_sessions.get(host_id)
    if session_info and session_info.get('guest_sid') == request.sid:
        end_guest_stage_session(host_id, reason='guest_left')


@socketio.on('remove_stage_guest')
def handle_remove_stage_guest(data):
    host_id = socket_host_lookup.get(request.sid)
    if not host_id:
        return
    end_guest_stage_session(host_id, reason='host_removed')

@socketio.on('webrtc_offer')
def handle_webrtc_offer(data):
    """Forward WebRTC offer from host to specific guest"""
    target_id = data.get('target_id')
    if target_id:
        emit('webrtc_offer', {
            'offer': data.get('offer'),
            'sender_id': request.sid
        }, room=target_id)

@socketio.on('webrtc_answer')
def handle_webrtc_answer(data):
    """Forward WebRTC answer from guest to host"""
    target_id = data.get('target_id')
    if target_id:
        emit('webrtc_answer', {
            'answer': data.get('answer'),
            'sender_id': request.sid
        }, room=target_id)

@socketio.on('webrtc_ice_candidate')
def handle_ice_candidate(data):
    """Forward ICE candidates between peers"""
    target_id = data.get('target_id')
    if target_id:
        emit('webrtc_ice_candidate', {
            'candidate': data.get('candidate'),
            'sender_id': request.sid
        }, room=target_id)

@socketio.on('broadcast_offer')
def handle_broadcast_offer(data):
    """Host broadcasts WebRTC offer to all viewers in the room"""
    host_id = data.get('host_id')
    if host_id:
        emit('webrtc_offer', {
            'offer': data.get('offer'),
            'sender_id': request.sid
        }, room=host_id, skip_sid=request.sid)

@socketio.on('send_like')
def handle_like(data):
    """Handle like reaction (👍🏾)"""
    host_id = data.get('host_id')
    count = data.get('count', 1)
    
    if host_id and host_id in live_streams:
        live_streams[host_id]['likes'] = live_streams[host_id].get('likes', 0) + count
        
        # Broadcast to all viewers and host
        emit('reaction_update', {
            'type': 'like',
            'count': count,
            'total_likes': live_streams[host_id]['likes']
        }, room=host_id)

@socketio.on('send_love')
def handle_love(data):
    """Handle love reaction (❤️)"""
    host_id = data.get('host_id')
    
    if host_id and host_id in live_streams:
        live_streams[host_id]['loves'] = live_streams[host_id].get('loves', 0) + 1
        
        # Broadcast to all viewers and host
        emit('reaction_update', {
            'type': 'love',
            'total_loves': live_streams[host_id]['loves']
        }, room=host_id)

@socketio.on('send_comment')
def handle_comment(data):
    """Handle live comment"""
    host_id = data.get('host_id')
    username = data.get('username', 'Guest')
    message = data.get('message', '')
    is_host = data.get('is_host', False)
    
    if host_id and message:
        if host_id not in live_comments:
            live_comments[host_id] = []
        
        comment_obj = {
            'id': len(live_comments[host_id]) + 1,
            'username': username,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'hidden': False,
            'replies': [],
            'likes': 0,
            'is_host': bool(is_host)
        }
        
        live_comments[host_id].append(comment_obj)
        
        # Broadcast comment to all viewers and host
        emit('new_comment', comment_obj, room=host_id)

@socketio.on('delete_comment')
def handle_delete_comment(data):
    """Host deletes a comment"""
    host_id = data.get('host_id')
    comment_id = data.get('comment_id')
    
    if host_id and host_id in live_comments:
        live_comments[host_id] = [c for c in live_comments[host_id] if c['id'] != comment_id]
        
        # Remove from hidden list if it was hidden
        if host_id in hidden_comments and comment_id in hidden_comments[host_id]:
            hidden_comments[host_id].remove(comment_id)
        
        # Notify all viewers that comment was deleted
        emit('comment_deleted', {'comment_id': comment_id}, room=host_id)

@socketio.on('hide_comment')
def handle_hide_comment(data):
    """Host hides a comment (invisible to viewers, visible to host)"""
    host_id = data.get('host_id')
    comment_id = data.get('comment_id')
    
    if host_id and host_id in live_comments:
        # Mark comment as hidden
        for comment in live_comments[host_id]:
            if comment['id'] == comment_id:
                comment['hidden'] = True
                break
        
        # Track in hidden comments
        if host_id not in hidden_comments:
            hidden_comments[host_id] = []
        if comment_id not in hidden_comments[host_id]:
            hidden_comments[host_id].append(comment_id)
        
        # Notify all viewers to hide comment
        emit('comment_hidden', {'comment_id': comment_id}, room=host_id)

@socketio.on('unhide_comment')
def handle_unhide_comment(data):
    """Host unhides a previously hidden comment"""
    host_id = data.get('host_id')
    comment_id = data.get('comment_id')
    
    if host_id and host_id in live_comments:
        # Mark comment as not hidden
        for comment in live_comments[host_id]:
            if comment['id'] == comment_id:
                comment['hidden'] = False
                break
        
        # Remove from hidden list
        if host_id in hidden_comments and comment_id in hidden_comments[host_id]:
            hidden_comments[host_id].remove(comment_id)
        
        # Notify all viewers to show comment
        emit('comment_unhidden', {'comment_id': comment_id}, room=host_id)

@socketio.on('reply_to_comment')
def handle_reply_to_comment(data):
    """Host replies to a comment"""
    host_id = data.get('host_id')
    comment_id = data.get('comment_id')
    reply_message = data.get('reply_message', '')
    
    if host_id and comment_id and reply_message and host_id in live_comments:
        # Find the comment and add reply
        for comment in live_comments[host_id]:
            if comment['id'] == comment_id:
                reply_obj = {
                    'id': len(comment['replies']) + 1,
                    'username': 'Host',
                    'message': reply_message,
                    'timestamp': datetime.now().isoformat()
                }
                comment['replies'].append(reply_obj)
                
                # Broadcast reply to all viewers and host
                emit('comment_reply_added', {
                    'comment_id': comment_id,
                    'reply': reply_obj
                }, room=host_id)
                break

@socketio.on('like_comment')
def handle_like_comment(data):
    """Host likes a comment"""
    host_id = data.get('host_id')
    comment_id = data.get('comment_id')
    
    if host_id and comment_id and host_id in live_comments:
        # Find comment and increment likes
        for comment in live_comments[host_id]:
            if comment['id'] == comment_id:
                comment['likes'] = comment.get('likes', 0) + 1
                
                # Broadcast like update to all
                emit('comment_liked', {
                    'comment_id': comment_id,
                    'likes': comment['likes']
                }, room=host_id)
                break

@app.route('/api/stream-stats/<host_id>', methods=['GET'])
def get_stream_stats(host_id):
    """Get current stream statistics"""
    if host_id in live_streams:
        return jsonify({
            'likes': live_streams[host_id].get('likes', 0),
            'loves': live_streams[host_id].get('loves', 0),
            'viewers': live_streams[host_id].get('viewers', 0),
            'comments': live_comments.get(host_id, [])
        })
    return jsonify({'error': 'Stream not found'}), 404

if __name__ == '__main__':
    print("=" * 60)
    print("🌅 Dawn's Resilience Podcast Platform")
    print("=" * 60)
    print("Server running on: http://localhost:5110")
    host_user, _ = get_host_credentials()
    print("Unified Entry: http://localhost:5110")
    print("Host login available only from the guest interface button")
    if host_user:
        print(f"Host credentials loaded from environment for user: {host_user}")
    else:
        print("WARNING: Host USERNAME/PASSWORD environment variables are not configured.")
    print("🔴 Live Streaming: ENABLED (WebRTC + WebSocket)")
    print("=" * 60)
    socketio.run(app, debug=True, host='0.0.0.0', port=5110, allow_unsafe_werkzeug=True)
