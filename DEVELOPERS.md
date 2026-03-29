# GChat Developer Documentation

This document provides a detailed, developer-focused explanation of the inner workings of the GChat application. It covers the signaling process, peer-to-peer connection establishment, and the protocols for chat and file transfers.

## 1. Core Technologies

- **WebRTC (`aiortc` library):** Used for establishing direct peer-to-peer data channels between clients. This allows for low-latency, secure, and direct communication without data passing through a central server.
- **MQTT (`paho-mqtt` library):** Functions as the signaling mechanism. A public broker (`broker.hivemq.com`) is used to exchange the metadata required to bootstrap the WebRTC connection.
- **Asyncio:** The application's concurrency model is built on Python's `asyncio`, enabling it to handle network I/O and user input efficiently.

## 2. The Rendezvous Process (Signaling)

Before a direct P2P connection can be made, peers need a way to find and exchange connection information with each other. This process is called signaling. GChat uses a public MQTT broker for this purpose.

1.  **Initialization:**
    - Each client generates a unique 8-character ID (`MY_ID`).
    - It connects to the MQTT broker at `broker.hivemq.com` and subscribes to a hardcoded topic: `gchat/gchat_secure_room_77`.

2.  **Peer Discovery:**
    - Upon starting, a client publishes a `{"type": "startup"}` message to the MQTT topic. This message announces its presence to any other clients listening on the topic.

3.  **Offer/Answer Exchange:**
    - When an existing client (Client A) receives the `startup` message from a new client (Client B), it initiates the WebRTC connection process.
    - **Offer:** Client A creates an SDP (Session Description Protocol) offer using `pc.createOffer()`. This offer contains the necessary information for Client B to connect to it (IP addresses, codecs, etc.). This offer is then sent as a JSON payload via MQTT.
      ```json
      {
        "sdp": "v=0
o=- 5241... s=-
...",
        "type": "offer",
        "sender": "client_A_id"
      }
      ```
    - **Answer:** Client B receives the offer, sets it as its remote description (`pc.setRemoteDescription()`), and creates an SDP answer using `pc.createAnswer()`. This answer is sent back to Client A via MQTT.
      ```json
      {
        "sdp": "v=0
o=- 2315... s=-
...",
        "type": "answer",
        "sender": "client_B_id"
      }
      ```
    - Once Client A receives the answer and sets it as its remote description, the P2P connection is established.

## 3. Connection Establishment

The P2P connection is managed by the `RTCPeerConnection` object from the `aiortc` library.

- **STUN Server:** A public Google STUN server (`stun:stun.l.google.com:19302`) is used. Its role is to help clients discover their public IP address and the type of NAT they are behind, which is crucial for establishing a connection.
- **Data Channel:** A single data channel labeled "chat" is created. This channel is the conduit for all communication (both text messages and file data) between the peers. The `setup_listeners` method attaches `on("open")` and `on("message")` event handlers to this channel.

## 4. Chat Procedure

Text messages are exchanged in a simple JSON format over the "chat" data channel.

- **Message Format:**
  ```json
  {
    "type": "text",
    "content": "Your message here"
  }
  ```
- **Sending:** When a user inputs a message, it is wrapped in this JSON structure and sent using `channel.send()`.
- **Receiving:** The `on("message")` handler checks the incoming data. If it's a string, it's parsed as JSON. If the `type` is "text", the content is displayed to the user.

## 5. File Transfer Procedure

The file transfer protocol is designed to handle large files by streaming them in chunks.

1.  **Initiation (`f_start`):**
    - The sender initiates the transfer by sending a JSON control message. This message informs the receiver to prepare for an incoming file.
      ```json
      {
        "type": "f_start",
        "name": "document.pdf",
        "size": 1048576
      }
      ```
    - Upon receiving this, the receiver initializes variables to store the incoming file chunks (`incoming_chunks`) and track progress.

2.  **Data Transmission (`f_data`):**
    - The sender reads the file in chunks of 16KB.
    - Each chunk is sent directly over the data channel as a raw binary payload.
    - **Buffer Management:** To prevent the sender from overwhelming the receiver or the network buffer, there is a simple backpressure mechanism. Before sending a new chunk, the sender checks `self.channel.bufferedAmount`. If this value exceeds 1MB, it pauses briefly (`asyncio.sleep(0.05)`) to allow the buffer to drain.
    - The receiver's `on("message")` handler checks if the received data is binary (`isinstance(m, str)` is false). If so, it appends the binary chunk to the `incoming_chunks` list and updates the received byte count.

3.  **Termination (`f_end`):**
    - After the last chunk has been sent, the sender sends a final JSON control message:
      ```json
      {
        "type": "f_end"
      }
      ```
    - When the receiver gets this message, it joins all the received chunks and writes the result to a new file in the user's `Downloads` directory. The saved filename is prefixed with `rec_` to avoid overwriting existing files.
