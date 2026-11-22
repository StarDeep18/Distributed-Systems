import socket
import threading

SERVER_IP = "11.12.3.60"
PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, PORT))

print("Connected to Server.")
print("Type 'exit' to end the chat.\n")


# Receive messages
def receive_messages():
    while True:
        try:
            message = client.recv(1024).decode()

            if not message:
                break

            if message.lower() == "exit":
                print("\nServer disconnected.")
                break

            print(f"\nServer: {message}")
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

    client.send(message.encode())

    if message.lower() == "exit":
        break


client.close()