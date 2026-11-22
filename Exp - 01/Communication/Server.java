import java.io.*;
import java.net.*;
import java.util.Scanner;

public class Server {

    public static void main(String[] args) throws Exception {

        int PORT = 5000;

        ServerSocket serverSocket = new ServerSocket(PORT);

        System.out.println("Server started...");
        System.out.println("Waiting for client...");

        Socket socket = serverSocket.accept();

        System.out.println("Client connected: "
                + socket.getInetAddress().getHostAddress());

        BufferedReader input = new BufferedReader(
                new InputStreamReader(socket.getInputStream()));

        PrintWriter output = new PrintWriter(
                socket.getOutputStream(), true);

        Scanner scanner = new Scanner(System.in);

        // Thread for receiving messages
        Thread receiveThread = new Thread(() -> {
            try {
                String message;

                while ((message = input.readLine()) != null) {

                    if (message.equalsIgnoreCase("exit")) {
                        System.out.println("\nClient disconnected.");
                        break;
                    }

                    System.out.println("\nClient: " + message);
                    System.out.print("You: ");
                }

            } catch (IOException e) {
                System.out.println("Connection closed.");
            }
        });

        receiveThread.start();

        // Main thread for sending messages
        while (true) {

            System.out.print("You: ");
            String message = scanner.nextLine();

            output.println(message);

            if (message.equalsIgnoreCase("exit")) {
                break;
            }
        }

        socket.close();
        serverSocket.close();
        scanner.close();
    }
}

