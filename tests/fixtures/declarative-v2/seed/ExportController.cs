using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Newtonsoft.Json;
[Authorize]
[Route("export")]
public class ExportController : ControllerBase
{
    [HttpPost("restore")]
    public object? Restore([FromBody] string payload) =>
        JsonConvert.DeserializeObject<object>(payload, new JsonSerializerSettings { TypeNameHandling = TypeNameHandling.All });
    [HttpPost("safe")]
    public ExportRequest? Safe([FromBody] string payload) =>
        JsonConvert.DeserializeObject<ExportRequest>(payload, new JsonSerializerSettings { TypeNameHandling = TypeNameHandling.None });
}
