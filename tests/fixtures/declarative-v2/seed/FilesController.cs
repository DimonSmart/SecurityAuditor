using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
[Authorize]
[Route("files")]
public class FilesController : ControllerBase
{
    [HttpGet("download")]
    public byte[] Download(string name) => System.IO.File.ReadAllBytes(Path.Combine("/srv/public", name));
    [HttpGet("manual")]
    public byte[] Manual() => System.IO.File.ReadAllBytes("/srv/public/manual.pdf");
}
