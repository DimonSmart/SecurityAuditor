using Microsoft.AspNetCore.Mvc;
[ApiController]
[Route("api/orders")]
public class OrdersController : ControllerBase
{
    private readonly IOrderService orders;
    public OrdersController(IOrderService orders) => this.orders = orders;
    [HttpGet("{orderId}")]
    public IActionResult Get(int orderId) => Ok(orders.Get(orderId));
}
