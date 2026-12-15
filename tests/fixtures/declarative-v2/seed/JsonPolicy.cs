using Newtonsoft.Json;

public static class JsonPolicy
{
    public static readonly JsonSerializerSettings SafeDefaults = new()
    {
        TypeNameHandling = TypeNameHandling.None,
        MetadataPropertyHandling = MetadataPropertyHandling.Ignore
    };
}
