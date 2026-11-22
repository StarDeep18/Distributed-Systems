import socket
import os

HOST = "11.12.3.60"
PORT = 6000

# Use the folder from which this program is running
FOLDER_PATH = os.getcwd()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

print("Peer File Server started...")
print("Shared Folder:", FOLDER_PATH)
print("Waiting for peer...")

conn, address = server.accept()

print("Peer connected:", address)

# Get actual files from the folder
files = os.listdir(FOLDER_PATH)

# Send the number of files
conn.send(str(len(files)).encode())

# Send each actual file name
for file in files:
    conn.send((file + "\n").encode())

print("File list sent successfully.")

conn.close()
server.close()

