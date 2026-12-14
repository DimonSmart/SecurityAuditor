using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
[Authorize]
[Route("preview")]
public class FetchController(HttpClient client) : ControllerBase
{
    [HttpGet("remote")]
    public Task<string> Preview(string url) => client.GetStringAsync(url);
    [HttpGet("help")]
    public Task<string> Help() => client.GetStringAsync("https://example.invalid/help");
}
