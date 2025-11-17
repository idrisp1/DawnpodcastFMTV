# Live Streaming - Quick Start Guide

## 🎬 For Hosts: How to Go Live

### Step 1: Login
1. Visit http://localhost:5110 in Google Chrome
2. Click the **"🔐 Host Login"** button in the header
3. Enter the credentials defined in your `.env` (`USERNAME` / `PASSWORD`) to reach the host dashboard

### Step 2: Prepare Your Stream
1. Click the **"🔴 Go Live"** tab (first tab in dashboard)
2. Enter a catchy stream title (e.g., "Morning Motivation Session")
3. Choose your stream type:
   - **Video + Audio** ➜ Full video with camera and microphone
   - **Audio Only** ➜ Just your voice (podcast-style)

### Step 3: Start Broadcasting
1. Click the big red **"🔴 GO LIVE"** button
2. **Allow camera/microphone access** when your browser asks
3. You'll see your preview (video) or audio indicator
4. The system automatically notifies all guests you're live!

### Step 4: During the Stream
- **Watch viewer count** ➜ See "👥 X viewers" in real-time
- **Mute yourself** ➜ Click "🎤 Mute" button
- **Turn off camera** ➜ Click "📹 Camera Off" (video streams only)
- **Monitor quality** ➜ Check your preview is smooth

### Step 5: End Your Stream
1. Click **"⏹️ END STREAM"** button (red, bottom)
2. Confirm you want to end
3. All viewers are notified
4. Stream data is saved

---

## 📺 For Guests: How to Watch Live

### When Host Goes Live
1. You're on http://localhost:5110 (guest dashboard)
2. A red **"🔴 LIVE NOW"** section appears at the top
3. You might see a browser notification (if enabled)

### Joining the Stream
1. Click **"📡 Join Stream"** button
2. Wait 1-2 seconds for connection
3. Video/audio starts playing automatically!
4. You'll see how many others are watching

### During the Stream
- **Mute audio** ➜ Click "🔇 Mute" to control volume
- **Stay updated** ➜ Viewer count updates live
- **Keep watching** ➜ Stream continues until host ends

### Leaving the Stream
1. Click **"🚪 Leave Stream"** button
2. You'll still see the live section in case you want to rejoin
3. When host ends stream, section disappears

---

## ⚡ Quick Troubleshooting

### "Can't access camera/microphone"
- **Grant permissions** when browser asks
- Check Windows Settings > Privacy > Camera/Microphone
- Make sure no other app is using the camera
- Try restarting your browser

### "Stream won't connect"
- **Refresh the page** (F5)
- Check your internet connection
- Make sure port 5110 isn't blocked by firewall
- Try a different browser (Chrome recommended)

### "Poor video quality"
- **Check your upload speed** (need 2+ Mbps for video)
- Close other programs using bandwidth
- Switch to **Audio Only** mode
- Use wired ethernet instead of WiFi

### "No one can see my stream"
- Make sure you clicked **"GO LIVE"** (not just opened the tab)
- Check that guests are on http://localhost:5110
- Have guests refresh their page
- Verify your firewall allows connections

---

## 💡 Pro Tips

### For Hosts
✅ **Test first**: Go live briefly to test camera/mic before the real stream  
✅ **Good lighting**: Position yourself facing a window or use a lamp  
✅ **Quiet space**: Minimize background noise  
✅ **Stable internet**: Use wired connection when possible  
✅ **Engage viewers**: Welcome them by name if you see count increase  
✅ **Have a plan**: Prepare talking points or questions

### For Guests
✅ **Good headphones**: Improves audio quality and prevents echo  
✅ **Stable connection**: Avoid watching on poor mobile data  
✅ **Interact**: If host has chat (future feature), participate!  
✅ **Fullscreen mode**: Click fullscreen on video player for better view  
✅ **Bookmark**: Save the guest page for quick access

---

## 📊 What You Can Do

### Host Features
| Feature | Description |
|---------|-------------|
| 🎥 Video Streaming | Broadcast your camera feed |
| 🎙️ Audio Streaming | Voice-only broadcasts |
| 👥 Viewer Count | See how many watching live |
| 🔇 Mute Control | Toggle your microphone |
| 📹 Camera Toggle | Turn camera on/off mid-stream |
| ⏹️ End Stream | Stop broadcasting anytime |

### Guest Features
| Feature | Description |
|---------|-------------|
| 📡 Join/Leave | Connect to or leave stream |
| 🔇 Mute Audio | Control your playback volume |
| 👥 See Viewers | Know how many watching |
| 🔔 Notifications | Get alerted when host goes live |
| 📱 Responsive | Works on mobile and desktop |

---

## 🌐 Supported Browsers

| Browser | Video | Audio | Notes |
|---------|-------|-------|-------|
| Chrome 90+ | ✅ | ✅ | **Best experience** |
| Firefox 88+ | ✅ | ✅ | Excellent |
| Edge 90+ | ✅ | ✅ | Excellent |
| Safari 15+ | ⚠️ | ✅ | Limited WebRTC support |
| Mobile Chrome | ✅ | ✅ | Good on 4G/5G |
| Mobile Safari | ⚠️ | ✅ | Limited features |

---

## 🎯 Best Practices

### Stream Preparation (5 minutes before)
1. Test camera/mic in separate app first
2. Close unnecessary browser tabs
3. Check lighting and framing
4. Have talking points ready
5. Silence phone notifications

### During Stream
1. Welcome new viewers
2. Interact with audience (when chat available)
3. Keep energy high
4. Stay on topic
5. Monitor viewer count for engagement

### After Stream
1. Thank viewers for joining
2. Tease next stream topic
3. Check analytics in host dashboard
4. Note what worked well
5. Plan improvements

---

## 📞 Need Help?

### Quick Checks
- [ ] Granted browser permissions?
- [ ] On correct URL (localhost:5110)?
- [ ] Used correct login credentials?
- [ ] Internet connection stable?
- [ ] Browser up to date?

### Still Having Issues?
1. Check browser console (F12) for errors
2. Read full docs: `LIVE_STREAMING_DOCS.md`
3. Review README.md troubleshooting section
4. Contact: dawn@resilience.com

---

## 🚀 Ready to Stream!

**Remember**: 
- Both hosts and guests start at http://localhost:5110 (hosts authenticate via the in-page button)
- Host credentials come from environment variables (`USERNAME` / `PASSWORD`). The default `.env` in this repo uses `Dawn1204` / `Dawnjpodcast1204!`—update them as needed before deploying.
- First time? Grant permissions!
- Have fun and be authentic! 🎉

---

*Happy Streaming! 🌅*
