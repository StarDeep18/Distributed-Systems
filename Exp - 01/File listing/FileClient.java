import java.io.*;
import java.net.*;

public class FileClient {

    public static void main(String[] args) throws Exception {

        String SERVER_IP = "11.12.3.60";
        int PORT = 6000;

        Socket socket = new Socket(SERVER_IP, PORT);

        System.out.println("Connected to Peer File Server.");
        System.out.println("Server IP: " + SERVER_IP);
        System.out.println();
        System.out.println("Files available in the shared folder:");
        System.out.println("--------------------------------------");

        BufferedReader input = new BufferedReader(
                new InputStreamReader(socket.getInputStream()));

        String fileName;
        int count = 0;

        while ((fileName = input.readLine()) != null) {

            if (fileName.equals("END")) {
                break;
            }

            count++;
            System.out.println(count + ". " + fileName);
        }

        System.out.println("--------------------------------------");
        System.out.println("Total files: " + count);

        socket.close();
    }
}