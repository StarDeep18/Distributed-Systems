import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.util.Scanner;

public class FileClient {

    public static void main(String[] args) {

        Scanner scanner = new Scanner(System.in);

        try {
            // Get file path from user
            System.out.print("Enter the path of the file to send: ");
            String filePath = scanner.nextLine();

            File file = new File(filePath);

            // Check whether file exists
            if (!file.exists()) {
                System.out.println("File does not exist!");
                return;
            }

            // Read file into byte array
            byte[] fileData = Files.readAllBytes(file.toPath());

            // Connect to RMI registry
            // Use "localhost" if server and client are on same computer
            Registry registry =
                    LocateRegistry.getRegistry("localhost", 1099);

            // Get remote object
            FileTransfer server =
                    (FileTransfer) registry.lookup("FileTransferService");

            System.out.println();
            System.out.println("Connected to server.");
            System.out.println("Sending file: " + file.getName());

            // Send file using remote method
            server.sendFile(file.getName(), fileData);

            System.out.println("File sent successfully!");

        } catch (IOException e) {
            System.out.println("Client error: " + e.getMessage());

        } catch (Exception e) {
            System.out.println("Unexpected error: " + e.getMessage());

        } finally {
            scanner.close();
        }
    }
}