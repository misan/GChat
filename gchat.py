import asyncio
import json
import os
import uuid
from aiortc import RTCPeerConnection, RTCSessionDescription, RTCConfiguration, RTCIceServer
import paho.mqtt.client as mqtt

# --- Configuration ---
ROOM_NAME = "gchat_secure_room_77" 
MQTT_BROKER = "broker.hivemq.com"
DOWNLOAD_DIR = os.path.expanduser("~/Downloads")
MY_ID = str(uuid.uuid4())[:8] 

# Using Google STUN for NAT Traversal
ICE_CONFIG = RTCConfiguration(
    iceServers=[RTCIceServer(urls=["stun:stun.l.google.com:19302"])]
)

class GChat:
    def __init__(self):
        self.pc = RTCPeerConnection(configuration=ICE_CONFIG)
        self.channel = None
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
        
        # Receiver state
        self.incoming_chunks = []
        self.incoming_name = ""
        self.incoming_total = 0
        self.incoming_received = 0

    async def start(self):
        loop = asyncio.get_running_loop()
        
        # Initialize Data Channel
        self.channel = self.pc.createDataChannel("chat")
        self.setup_listeners(self.channel)
        self.pc.on("datachannel", lambda chan: self.setup_listeners(chan))

        # MQTT Signaling Setup
        self.client.on_message = lambda c, u, m: loop.call_soon_threadsafe(
            lambda: asyncio.create_task(self.handle_signaling(json.loads(m.payload.decode())))
        )
        self.client.connect(MQTT_BROKER, 1883, 60)
        self.client.subscribe(f"gchat/{ROOM_NAME}")
        self.client.loop_start()

        print(f"[*] GChat {MY_ID} active. Room: {ROOM_NAME}")
        await self.send_signal({"type": "startup"})

        while True:
            msg = await loop.run_in_executor(None, input, "You: ")
            if msg.startswith("/file "):
                await self.send_file(msg.split(" ", 1)[1])
            elif self.channel and self.channel.readyState == "open":
                self.channel.send(json.dumps({"type": "text", "content": msg}))
            else:
                print("[!] Connection not ready.")

    def setup_listeners(self, channel):
        @channel.on("open")
        def on_open(): print("\n[+] P2P Connected! Use /file <path> to send files.")
        
        @channel.on("message")
        def on_msg(m):
            data = json.loads(m)
            if data["type"] == "text":
                print(f"\nPeer: {data['content']}\nYou: ", end="", flush=True)
            else:
                self.handle_file_transfer(data)

    async def send_signal(self, payload):
        payload["sender"] = MY_ID
        self.client.publish(f"gchat/{ROOM_NAME}", json.dumps(payload))

    async def handle_signaling(self, data):
        if data.get("sender") == MY_ID: return
        
        if data.get("type") == "startup":
            offer = await self.pc.createOffer()
            await self.pc.setLocalDescription(offer)
            await self.send_signal({"sdp": self.pc.localDescription.sdp, "type": self.pc.localDescription.type})
        elif "sdp" in data:
            desc = RTCSessionDescription(sdp=data["sdp"], type=data["type"])
            if desc.type == "offer":
                await self.pc.setRemoteDescription(desc)
                ans = await self.pc.createAnswer()
                await self.pc.setLocalDescription(ans)
                await self.send_signal({"sdp": self.pc.localDescription.sdp, "type": self.pc.localDescription.type})
            elif desc.type == "answer":
                await self.pc.setRemoteDescription(desc)

    async def send_file(self, path):
        path = os.path.expanduser(path)
        if not os.path.exists(path):
            print(f"[!] File not found: {path}"); return

        name, size = os.path.basename(path), os.path.getsize(path)
        chunk_size = 16384 # 16KB
        sent = 0

        self.channel.send(json.dumps({"type": "f_start", "name": name, "size": size}))

        with open(path, "rb") as f:
            while True:
                # --- BUFFER PROTECTION ---
                # If buffer > 1MB, wait for it to clear before adding more
                while self.channel.bufferedAmount > 1048576:
                    await asyncio.sleep(0.05)

                chunk = f.read(chunk_size)
                if not chunk: break
                
                self.channel.send(json.dumps({"type": "f_data", "data": chunk.hex()}))
                sent += len(chunk)
                print(f"\r[*] Sending: {(sent/size)*100:.1f}%", end="", flush=True)

        self.channel.send(json.dumps({"type": "f_end"}))
        print(f"\n[*] Sent {name} successfully.")

    def handle_file_transfer(self, data):
        t = data["type"]
        if t == "f_start":
            self.incoming_chunks, self.incoming_name = [], data["name"]
            self.incoming_total, self.incoming_received = data["size"], 0
        elif t == "f_data":
            self.incoming_chunks.append(data["data"])
            self.incoming_received += (len(data["data"]) // 2)
            pct = (self.incoming_received / self.incoming_total) * 100
            print(f"\r[*] Receiving: {pct:.1f}%", end="", flush=True)
        elif t == "f_end":
            if not os.path.exists(DOWNLOAD_DIR): os.makedirs(DOWNLOAD_DIR)
            path = os.path.join(DOWNLOAD_DIR, f"rec_{self.incoming_name}")
            with open(path, "wb") as f:
                for c in self.incoming_chunks: f.write(bytes.fromhex(c))
            print(f"\n[!] File saved: {path}\nYou: ", end="", flush=True)

if __name__ == "__main__":
    try:
        asyncio.run(GChat().start())
    except KeyboardInterrupt:
        pass
