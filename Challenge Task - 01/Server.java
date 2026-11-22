import java.io.*;
import java.net.*;

public class Server {

    public static void main(String[] args) throws Exception {

        String SERVER_IP = "11.12.3.60";
        int PORT = 5000;

        int sharedValue = 10;

        ServerSocket serverSocket = new ServerSocket(PORT);

        System.out.println("PC1: DSM Server started...");
        System.out.println("Server IP: " + SERVER_IP);
        System.out.println("Waiting for PC2...");

        Socket socket = serverSocket.accept();

        System.out.println("Connected to client: "
                + socket.getInetAddress().getHostAddress());

        DataInputStream input =
                new DataInputStream(socket.getInputStream());

        DataOutputStream output =
                new DataOutputStream(socket.getOutputStream());

        System.out.println("Initial shared value: " + sharedValue);

        // Send shared variable to PC2
        output.writeInt(sharedValue);
        output.flush();

        // Receive updated value from PC2
        int updatedValue = input.readInt();

        sharedValue = updatedValue;

        System.out.println("Updated shared value: " + sharedValue);

        socket.close();
        serverSocket.close();
    }
}