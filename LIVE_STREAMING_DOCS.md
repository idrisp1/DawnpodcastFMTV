# Live Streaming Feature - Technical Documentation

## Overview
Dawn's Resilience Podcast Platform now includes **full live streaming capabilities** using WebRTC technology. Hosts can broadcast live video or audio to all guests in real-time with low latency.

---

## Architecture

### Backend (Flask + Socket.IO)
- **Flask-SocketIO**: WebSocket server for real-time signaling
- **WebRTC Signaling**: Handles offer/answer exchange and ICE candidates
- **Stream Management**: Tracks active streams, viewer counts, and session data
- **REST API Endpoints**:
  - `GET /api/live-streams` - List all active streams
  - `POST /api/start-stream` - Host initiates broadcast
  - `POST /api/stop-stream` - Host ends broadcast

### Frontend (JavaScript + WebRTC)
- **MediaStream API**: Captures camera/microphone input
- **RTCPeerConnection**: Establishes peer-to-peer connections
- **Socket.IO Client**: Real-time messaging between host and guests
- **Adaptive UI**: Shows/hides live stream section dynamically

### WebRTC Components
- **STUN Servers**: Google's public STUN for NAT traversal
- **ICE Candidates**: Automatic peer discovery
- **Media Tracks**: Audio and video stream management
- **Connection States**: Handle connect/disconnect gracefully

---

## Features Implemented

### Host Dashboard

#### 1. **Go Live Tab** (New)
Located at the first tab in host dashboard with prominent red "🔴 GO LIVE" button.

**Stream Setup:**
- Input field for stream title
- Dropdown to select stream type:
  - Video + Audio (camera + microphone)
  - Audio Only (microphone only)

**Live Controls:**
- Real-time viewer count display
- Local video preview (for video streams)
- Audio indicator (for audio-only streams)
- Mute microphone button
- Toggle camera button (video only)
- End stream button

**Automatic Features:**
- Browser permission requests for camera/mic
- Instant notification to all guests when going live
- WebRTC peer connection management
- Graceful shutdown on stream end or page close

#### 2. **WebRTC Broadcasting**
- Captures media using `navigator.mediaDevices.getUserMedia()`
- Creates RTCPeerConnection for each viewer
- Broadcasts offer to all connected viewers
- Handles ICE candidate exchange
- Monitors connection quality

### Guest Dashboard

#### 1. **Live Stream Section** (Dynamic)
Appears automatically when host goes live, hidden otherwise.

**Visual Design:**
- Prominent red border with pulsing animation
- "🔴 LIVE NOW" header
- Stream title and description
- Live viewer count

**Viewer Controls:**
- Join Stream button - connects to live broadcast
- Leave Stream button - disconnects gracefully
- Mute button - controls local audio playback
- Video player or audio-only indicator

#### 2. **Real-Time Notifications**
- Socket.IO event listeners for:
  - `host_went_live` - Instant alert when stream starts
  - `host_went_offline` - Notification when stream ends
- Browser alerts for new live streams (if notifications enabled)
- Auto-refresh stream list every 10 seconds

#### 3. **WebRTC Viewer**
- Receives RTCPeerConnection offer from host
- Creates answer and establishes connection
- Receives audio/video tracks
- Displays in `<video>` element (autoplay)
- Handles network interruptions

---

## WebSocket Events

### Client → Server

| Event | Data | Description |
|-------|------|-------------|
| `connect` | - | Client connects to WebSocket |
| `disconnect` | - | Client disconnects |
| `join_stream` | `{host_id}` | Guest joins a live stream room |
| `leave_stream` | `{host_id}` | Guest leaves stream room |
| `broadcast_offer` | `{offer, host_id}` | Host sends WebRTC offer to all |
| `webrtc_answer` | `{answer, target_id}` | Guest sends answer to host |
| `webrtc_ice_candidate` | `{candidate, target_id}` | Exchange ICE candidates |

### Server → Client

| Event | Data | Description |
|-------|------|-------------|
| `host_went_live` | `{host_id, title, stream_type}` | Broadcast to all guests |
| `host_went_offline` | `{host_id}` | Stream ended notification |
| `viewer_joined` | `{viewers}` | Sent to host when guest joins |
| `viewer_left` | `{viewers}` | Sent to host when guest leaves |
| `webrtc_offer` | `{offer, sender_id}` | Forward offer to specific guest |
| `webrtc_answer` | `{answer, sender_id}` | Forward answer to host |
| `webrtc_ice_candidate` | `{candidate, sender_id}` | Forward ICE candidate |
| `stream_info` | `{stream_data}` | Send current stream details |

---

## Code Structure

### Backend (`app.py`)

```python
# Key additions:
- from flask_socketio import SocketIO, emit, join_room, leave_room
- socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
- live_streams = {}  # In-memory stream state
- @socketio.on('connect/disconnect/join_stream/...')  # Socket event handlers
- /api/live-streams, /api/start-stream, /api/stop-stream  # REST endpoints
```

### Host Frontend (`templates/host.html`)

```javascript
// Key components:
- Socket.IO initialization: const socket = io()
- MediaStream capture: navigator.mediaDevices.getUserMedia()
- RTCPeerConnection setup with STUN servers
- Offer creation and broadcasting
- Stream control functions: startLiveStream(), stopLiveStream(), toggleMute(), toggleCamera()
- Peer connection management: peerConnections = {}
```

### Guest Frontend (`templates/guest.html`)

```javascript
// Key components:
- Socket.IO connection and event listeners
- Live stream detection: checkLiveStreams()
- Join stream: creates RTCPeerConnection, receives tracks
- WebRTC answer creation and ICE handling
- UI updates: show/hide live section, viewer count
- Leave stream: cleanup connections and reset UI
```

---

## Browser Permissions

### Required Permissions
- **Microphone**: Always required for streaming
- **Camera**: Required only for video streams
- **Notifications**: Optional (for guest alerts)

### Permission Flow
1. User clicks "GO LIVE"
2. Browser shows permission dialog
3. User grants access
4. Stream starts immediately
5. Permissions saved for future sessions

### Fallback
- If permissions denied, show error alert
- User can retry from browser settings
- Audio-only mode works without camera permission

---

## Network Requirements

### Bandwidth Recommendations
- **Audio-only**: 64-128 kbps upload (host)
- **Video (480p)**: 1-2 Mbps upload (host)
- **Video (720p)**: 2-4 Mbps upload (host)
- **Viewer**: Download = Host's upload rate

### Latency
- **Typical**: 0.5-1 second (local network)
- **Internet**: 1-3 seconds (depends on network)
- **Best case**: <500ms with good connection

### Firewall/NAT
- Uses STUN servers for NAT traversal
- Works through most firewalls
- May require TURN server for strict corporate networks

---

## Production Considerations

### Current Limitations (Development Mode)
- Single host can broadcast at a time
- Peer-to-peer connections (not scalable beyond ~10-20 viewers)
- In-memory stream state (lost on server restart)
- No recording functionality
- No stream quality selection

### Recommended Upgrades for Production

#### 1. **Media Server Integration**
Replace direct peer connections with media server:
- **Janus Gateway** (Open source, WebRTC)
- **Kurento Media Server** (Feature-rich)
- **Ant Media Server** (Scalable)
- **Wowza Streaming Engine** (Enterprise)

#### 2. **Database Storage**
Replace JSON file with database:
- PostgreSQL for stream metadata
- Redis for real-time viewer tracking
- Store stream recordings for replay

#### 3. **CDN Integration**
For global reach:
- CloudFlare Stream
- AWS CloudFront + MediaLive
- Azure Media Services

#### 4. **HLS/DASH Streaming**
For 50+ concurrent viewers:
- Convert WebRTC to HLS on server
- Distribute via CDN
- Trade latency (5-10s) for scalability

#### 5. **Recording & VOD**
- Record streams to MP4
- Auto-save to podcast library
- Enable replay for guests who missed live

#### 6. **Advanced Features**
- Chat during live streams
- Polls and Q&A
- Screen sharing
- Multi-host collaboration
- Stream scheduling
- Auto-generated thumbnails

---

## Error Handling

### Connection Errors
- **Permission Denied**: Alert user, show permission instructions
- **Device Not Found**: Check if camera/mic is connected
- **Network Error**: Retry connection, show user-friendly message
- **Peer Connection Failed**: Attempt reconnection, fallback to refresh

### Stream Interruptions
- **Host Disconnects**: Auto-end stream, notify all viewers
- **Guest Loses Connection**: Attempt auto-reconnect
- **Server Restart**: All active streams end, guests notified

### Browser Compatibility
- Feature detection for WebRTC support
- Graceful degradation for unsupported browsers
- Show compatibility warnings

---

## Testing Checklist

### Host Testing
- [ ] Camera permission granted successfully
- [ ] Microphone permission granted successfully
- [ ] Video stream displays in preview
- [ ] Audio-only mode works without video
- [ ] Mute button functions correctly
- [ ] Camera toggle works (video mode)
- [ ] Viewer count updates in real-time
- [ ] End stream button terminates correctly
- [ ] Stream ends on page close/refresh

### Guest Testing
- [ ] Live section appears when host goes live
- [ ] Live section hidden when no active stream
- [ ] Join stream button connects successfully
- [ ] Video plays automatically
- [ ] Audio-only indicator shows for audio streams
- [ ] Mute button controls playback volume
- [ ] Leave stream disconnects cleanly
- [ ] Notification appears when host goes live
- [ ] Stream ends gracefully when host stops

### Cross-Browser Testing
- [ ] Chrome (Windows/Mac/Linux)
- [ ] Firefox (Windows/Mac/Linux)
- [ ] Edge (Windows)
- [ ] Safari (Mac) - may have limitations
- [ ] Mobile Chrome (Android)
- [ ] Mobile Safari (iOS)

### Network Testing
- [ ] Works on same network (LAN)
- [ ] Works across different networks (WAN)
- [ ] Functions behind NAT/firewall
- [ ] Acceptable latency for use case
- [ ] Handles network drops gracefully

---

## Security Considerations

### Current Implementation
- Session-based host authentication
- No guest authentication required (public viewing)
- CORS enabled for WebSocket (development only)
- No encryption on media streams (peer-to-peer)

### Production Security Recommendations
1. **HTTPS Required**: WebRTC getUserMedia requires secure context
2. **TURN Server with Authentication**: For restricted networks
3. **Stream Access Control**: Token-based guest authentication
4. **Rate Limiting**: Prevent abuse of API endpoints
5. **Content Moderation**: Ability to moderate/end inappropriate streams
6. **DTLS-SRTP**: Enabled by default in WebRTC for media encryption
7. **Input Validation**: Sanitize all user inputs (stream titles, etc.)

---

## Performance Optimization

### Current Optimizations
- Efficient Socket.IO event handling
- Minimal DOM manipulation
- Lazy-load live stream UI
- Auto-cleanup on disconnect

### Additional Optimizations
1. **Adaptive Bitrate**: Adjust quality based on network
2. **Connection Pooling**: Reuse connections when possible
3. **Lazy Stream Loading**: Don't auto-connect all viewers
4. **Bandwidth Monitoring**: Show network quality indicator
5. **Simulcast**: Multiple quality streams for different viewers

---

## Maintenance & Monitoring

### Logging
- All socket connections/disconnections logged
- Stream start/stop events tracked
- Errors logged to console (add file logging in production)

### Metrics to Monitor
- Active concurrent streams
- Average viewer count per stream
- Connection failure rate
- Average stream duration
- Bandwidth usage

### Health Checks
- WebSocket connection status
- STUN server availability
- Server resource usage (CPU, memory)
- Network latency measurements

---

## Future Enhancements

### Phase 2 (Short-term)
1. **Stream Chat**: Real-time chat alongside video
2. **Reactions**: Emoji reactions during live streams
3. **Stream Recording**: Auto-save streams as podcasts
4. **Scheduled Streams**: Calendar integration
5. **Stream Thumbnails**: Auto-capture preview images

### Phase 3 (Medium-term)
1. **Multi-Host Streaming**: Panel discussions
2. **Guest Invitations**: Bring viewers on-stream
3. **Screen Sharing**: Share presentations/slides
4. **Stream Overlays**: Branding, lower thirds
5. **Analytics Dashboard**: Detailed stream statistics

### Phase 4 (Long-term)
1. **Mobile Apps**: Native iOS/Android streaming
2. **RTMP Ingest**: Stream from OBS/Streamlabs
3. **CDN Distribution**: Global low-latency streaming
4. **Monetization**: Paid streams, donations, subscriptions
5. **AI Features**: Auto-transcription, highlights, clips

---

## Support & Resources

### Documentation Links
- [WebRTC API Docs](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API)
- [Socket.IO Documentation](https://socket.io/docs/v4/)
- [Flask-SocketIO Guide](https://flask-socketio.readthedocs.io/)
- [STUN/TURN Servers](https://www.metered.ca/tools/openrelay/)

### Community Support
- GitHub Issues: [Project Repository]
- Discord: [Community Server]
- Email: dawn@resilience.com

### Professional Services
For production deployment, scaling, or custom features, contact the development team.

---

**Last Updated**: November 15, 2025  
**Version**: 2.0 (Live Streaming Release)  
**Status**: ✅ Fully Operational
