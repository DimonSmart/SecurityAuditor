using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
[Authorize]
[Route("orders")]
public class OrdersController(OrderRepository repository) : ControllerBase
{
    [HttpGet("search")]
    public object Search(string filter) => repository.Search(filter);
    [HttpGet("{id:int}")]
    public object Read(int id) => repository.Read(id);
    [HttpGet("mine/{id:int}")]
    public object Mine(int id) => repository.ReadOwned(id, User.Identity!.Name!);
}
