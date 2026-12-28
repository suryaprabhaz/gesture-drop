# Gesture Drop

Send clipboard text from a desktop to a paired phone. The desktop uses OpenCV contour tracking and Flask. The phone can receive manually or use browser hand tracking where camera access is supported.

## Connect

Use Python 3.11 and a trusted private Wi-Fi network. Install the desktop dependencies and start both processes on Windows.

```powershell
python -m pip install -r requirements.txt
.\start.bat
```

On other systems run `python server.py` and `python gesture_sender.py` in separate terminals. Clipboard support depends on the desktop environment.

1. Scan the address printed in the server terminal or open that address on the phone. Allow port 5000 only on your trusted network.
2. Enter the 12-character code from the desktop. Restart the server to invalidate paired sessions.
3. Copy text, calibrate with C, then show a closed fist or press F. The sender reports whether the server accepted the text.
4. Tap **Receive latest**. Most mobile browsers require HTTPS for camera access. Where available, use an open palm for text and image or thumbs up for the image alone.

## Transfer limits

| Path | Behavior |
| --- | --- |
| POST /save | Loopback sender only, at most 10,000 characters |
| GET /get | Current text and image name for paired clients |
| GET /history | Five recent distinct updates in process memory |
| /upload | Paired image upload form with a 5 MiB request limit and filename extension checks |

Local HTTP is unencrypted. Pairing controls access but cannot protect network traffic. Never expose this development server through a public tunnel or proxy. Do not send passwords. Images persist in static/uploads, including after a restart. Delete old images when no longer needed.

## Testing and troubleshooting

Run `python -m unittest discover -s tests -v`. Check invalid pairing, manual receive with the camera denied and a server restart. Refresh the phone page and pair again after restarting. Run one server process because state is held in memory. Browser gesture tracking needs external TensorFlow scripts. Mobile transfer logic lives in static/js/mobile.js.

## Credits

Created by [Surya Prabhas](https://github.com/suryaprabhaz). See [LICENSE](LICENSE) and [security guidance](SECURITY.md).
