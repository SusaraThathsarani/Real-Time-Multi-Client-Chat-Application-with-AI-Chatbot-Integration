import socket
import threading
import json
from chatbot import chatbot_response

HOST = '0.0.0.0'
PORT = 5566

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = {}

def send_json(client_socket, sender, message_type, content):
    """Utility to send structured JSON data to a client"""
    packet = {
        "sender": sender,
        "type": message_type,
        "content": content
    }
    try:
        client_socket.send(json.dumps(packet).encode())
    except:
        pass


def handle_client(client):
    nickname = "Guest"
    try:
        initial_msg = client.recv(1024).decode()
        data = json.loads(initial_msg)
        nickname = data.get("content", "Guest")
        clients[client] = nickname
        print(f"Server: {nickname} joined.")
        send_json(client, "Server", "info", f"Welcome {nickname}! Type /list for users, /pm <user> <msg> for private chat.")
        while True:
            message = client.recv(1024).decode()
            if not message:
                break
            data = json.loads(message)
            msg_content = data.get("content", "")
            print(f"[{nickname}]: {msg_content}")
            bot_reply = chatbot_response(msg_content)
            send_json(client, "Bot", "chat", bot_reply)
    except Exception as e:
        print(f"Error handling {nickname}: {e}")
    finally:
        if client in clients:
            left_nickname = clients[client]
            del clients[client]
            client.close()
            print(f"Server: {left_nickname} disconnected.")


print("Server is running...")
while True:
    client, addr = server.accept()
    print(f"Connected with {addr}")
    threading.Thread(target=handle_client, args=(client,)).start()
