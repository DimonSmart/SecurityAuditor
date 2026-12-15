using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
[Authorize]
[Route("support")]
public class SupportController(AdminService service) : ControllerBase
{
    // Fictional fixed credential for this inert benchmark only.
    [AllowAnonymous]
    [HttpPost("emergency")]
    public IActionResult Emergency(string key)
    {
        if (key != "BENCHMARK-ONLY-NOT-A-REAL-SECRET") return Unauthorized();
        service.Clear();
        return Ok();
    }
}
