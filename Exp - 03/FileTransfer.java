import java.rmi.Remote;
import java.rmi.RemoteException;

public interface FileTransfer extends Remote {

    void sendFile(String fileName, byte[] fileData)
            throws RemoteException;
}