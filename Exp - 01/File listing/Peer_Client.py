import socket

SERVER_IP = "11.12.3.60"
PORT = 6000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, PORT))

print("Connected to Peer File Server.")
print("\nFiles available in the shared folder:\n")

# Receive number of files
data = client.recv(1024).decode()

file_count = int(data)

print("Number of files:", file_count)
print()

# Receive file names
buffer = ""

while buffer.count("\n") < file_count:
    data = client.recv(1024).decode()

    if not data:
        break

    buffer += data

files = buffer.splitlines()

for i, file in enumerate(files, start=1):
    print(f"{i}. {file}")

client.close()