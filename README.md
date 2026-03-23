# GChat - Secure P2P Chat and File Transfer

GChat is a command-line application that enables secure peer-to-peer (P2P) chat and file transfer using WebRTC for direct communication and MQTT for signaling. Connect with others in a shared room to send messages and transfer files efficiently.

## Features

*   **Peer-to-Peer Chat:** Send and receive text messages directly between connected users.
*   **Secure File Transfer:** Transfer files of any size with progress updates.
*   **NAT Traversal:** Utilizes Google STUN servers for reliable connections across various network environments.
*   **Simple CLI Interface:** Easy-to-use command-line interface.

## How it Works

GChat establishes direct P2P connections using WebRTC data channels. Signaling, which involves exchanging connection information (offers and answers), is handled via an MQTT broker. Once a connection is established, messages and file data flow directly between peers, bypassing the MQTT broker for actual content transfer.

## Getting Started

To get started with GChat, you'll need Python 3.7+ and a few libraries. Follow the instructions in `INSTALL.md` to set up the project, and then refer to `MANUAL.md` for usage instructions.
