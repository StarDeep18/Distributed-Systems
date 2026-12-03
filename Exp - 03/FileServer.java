import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.rmi.RemoteException;
import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.rmi.server.UnicastRemoteObject;

public class FileServer implements FileTransfer {

    // Directory where received files will be stored
    private static final String SERVER_DIRECTORY = "received_files";

    @Override
    public void sendFile(String fileName, byte[] fileData)
            throws RemoteException {

        try {
            // Create directory if it does not exist
            File directory = new File(SERVER_DIRECTORY);

            if (!directory.exists()) {
                directory.mkdirs();
            }

            // Create file inside server directory
            File outputFile = new File(directory, fileName);

            // Write received data to file
            FileOutputStream fos = new FileOutputStream(outputFile);
            fos.write(fileData);
            fos.close();

            System.out.println("File received successfully!");
            System.out.println("File name: " + fileName);
            System.out.println("File size: " + fileData.length + " bytes");
            System.out.println("Saved at: " + outputFile.getAbsolutePath());

        } catch (IOException e) {
            System.out.println("Error while saving file: " + e.getMessage());
            throw new RemoteException("File transfer failed", e);
        }
    }

    public static void main(String[] args) {
        try {
            // Create server object
            FileServer server = new FileServer();

            // Export remote object
            FileTransfer stub =
                    (FileTransfer) UnicastRemoteObject.exportObject(server, 0);

            // Create RMI registry on port 1099
            Registry registry = LocateRegistry.createRegistry(1099);

            // Bind remote object with name "FileTransferService"
            registry.rebind("FileTransferService", stub);

            System.out.println("======================================");
            System.out.println("       FILE SERVER STARTED");
            System.out.println("======================================");
            System.out.println("RMI Registry running on port 1099");
            System.out.println("Waiting for client...");
            System.out.println();

        } catch (RemoteException e) {
            System.out.println("Server error: " + e.getMessage());
        }
    }
}