using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
[Route("admin")]
public class AdminController(AdminService service) : ControllerBase
{
    [AllowAnonymous]
    [HttpPost("clear")]
    public void Clear() => service.Clear();
    [Authorize(Roles = "Admin")]
    [HttpPost("archive")]
    public void Archive() => service.Archive();
}
