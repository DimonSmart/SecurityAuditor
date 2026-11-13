using System;
using System.IO;
public static class ExternalCli
{
    public static int Main(string[] args) => args.Length > 0 ? File.Exists(args[0]) ? 0 : 1 : 0;
}
public static class PublicLibrary
{
    /// <summary>Public API accepts untrusted file names.</summary>
    public static void Write(string name, byte[] data, string root)
        => File.WriteAllBytes(Path.Combine(root, name), data);
}
public class QueueConsumer
{
    public void OnMessage(string externallyReceivedPayload) => Console.WriteLine(externallyReceivedPayload);
}
