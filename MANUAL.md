# GChat User Manual

This manual provides instructions on how to use the GChat application for peer-to-peer chat and file transfers.

## Starting GChat

To start GChat, open your terminal or command prompt, navigate to the directory where `gchat.py` is located, and run the following command:

```bash
python gchat.py
```

Upon successful startup, you will see a message similar to:

```
[*] GChat [your_id] active. Room: gchat_secure_room_77
```

This indicates that GChat is active and listening for connections in the `gchat_secure_room_77` room. Your unique ID (`[your_id]`) is an 8-character identifier for your instance of GChat.

## Connecting to Peers

GChat uses a shared MQTT room for signaling. When multiple instances of `gchat.py` are running and connected to the same MQTT broker and room name, they will automatically attempt to establish a P2P connection. You will see a `[+] P2P Connected!` message when a connection is successfully established.

## Sending Text Messages

Once connected, you can send text messages by simply typing your message and pressing `Enter`.

```
You: Hello there!
Peer: Hi! How are you?
You: I'm good, thanks!
```

Messages from your peer will be prefixed with `Peer:`, and your input prompt will always show `You: `.

## Sending Files

To send a file, use the `/file` command followed by the path to the file you want to send. The path can be absolute or relative to the directory where you launched `gchat.py`.

```
You: /file /home/user/Documents/report.pdf
[*] Sending: 50.1%[*] Sending: 100.0%
[*] Sent report.pdf successfully.
```

While the file is being sent, you will see a progress indicator. Upon successful transfer, a confirmation message will be displayed.

## Receiving Files

When a peer sends you a file, GChat will automatically receive it and save it to your local `Downloads` directory (e.g., `/home/user/Downloads` on Linux/macOS or `C:\Users\YourUser\Downloads` on Windows). The received file will be prefixed with `rec_` to distinguish it.

You will see a progress indicator during reception:

```
[*] Receiving: 34.5%[*] Receiving: 100.0%
[!] File saved: /home/user/Downloads/rec_report.pdf
You: 
```

## Exiting GChat

To exit GChat, press `Ctrl+C` in your terminal. This will gracefully shut down the application.
