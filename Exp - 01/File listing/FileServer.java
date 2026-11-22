import java.io.*;
import java.net.*;

public class FileServer {

    public static void main(String[] args) throws Exception {

        int PORT = 6000;

        File folder = new File(".");

        ServerSocket serverSocket = new ServerSocket(PORT);

        System.out.println("Peer File Server started...");
        System.out.println("Server IP: 11.12.3.60");
        System.out.println("Shared Folder: " + folder.getCanonicalPath());
        System.out.println("Waiting for peer...");

        Socket socket = serverSocket.accept();

        System.out.println("Peer connected: "
                + socket.getInetAddress().getHostAddress());

        PrintWriter output = new PrintWriter(
                socket.getOutputStream(), true);

        File[] files = folder.listFiles();

        if (files != null) {

            for (File file : files) {

                if (file.isFile()) {
                    output.println(file.getName());
                }
            }
        }

        output.println("END");

        System.out.println("File list sent successfully.");

        socket.close();
        serverSocket.close();
    }
}