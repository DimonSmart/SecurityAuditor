using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
[Authorize]
[Route("workflow")]
public class WorkflowController(WorkflowService service) : ControllerBase
{
    [HttpPost("approve")]
    public void Approve(int id) => service.Approve(id, User.Identity!.Name!);
    [HttpPost("request")]
    public void RequestReview(int id) => service.RequestReview(id, User.Identity!.Name!);
}
