import socket
import threading

HOST = "11.12.3.60"
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

print("Server started...")
print("Waiting for client...")

conn, address = server.accept()

print("Client connected:", address)
print("Type 'exit' to end the chat.\n")


# Receive messages
def receive_messages():
    while True:
        try:
            message = conn.recv(1024).decode()

            if not message:
                break

            if message.lower() == "exit":
                print("\nClient disconnected.")
                break

            print(f"\nClient: {message}")
            print("You: ", end="", flush=True)

        except:
            break


# Start receiving thread
thread = threading.Thread(target=receive_messages)
thread.daemon = True
thread.start()


# Send messages
while True:
    message = input("You: ")

    conn.send(message.encode())

    if message.lower() == "exit":
        break


conn.close()
server.close()