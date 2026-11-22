import java.io.*;
import java.net.*;
import java.util.Scanner;

public class Client {

    public static void main(String[] args) throws Exception {

        String SERVER_IP = "11.12.3.60";
        int PORT = 5000;

        Socket socket = new Socket(SERVER_IP, PORT);

        DataInputStream input =
                new DataInputStream(socket.getInputStream());

        DataOutputStream output =
                new DataOutputStream(socket.getOutputStream());

        System.out.println("PC2: Connected to DSM Server");
        System.out.println("Client IP: "
                + socket.getLocalAddress().getHostAddress());
        System.out.println("Server IP: " + SERVER_IP);

        // Receive shared variable from PC1
        int sharedValue = input.readInt();

        System.out.println("Value received from PC1: " + sharedValue);

        Scanner sc = new Scanner(System.in);

        System.out.print("Enter the new shared value: ");
        int newValue = sc.nextInt();

        // Modify shared variable
        sharedValue = newValue;

        System.out.println("Updated value: " + sharedValue);

        // Send updated value back to PC1
        output.writeInt(sharedValue);
        output.flush();

        System.out.println("Updated value sent to PC1");

        socket.close();
        sc.close();
    }
}