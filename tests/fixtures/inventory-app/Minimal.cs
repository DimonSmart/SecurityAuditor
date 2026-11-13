using Microsoft.AspNetCore.Builder;
public static class MinimalRoutes
{
    public static void Register(WebApplication app)
    {
        var api = app.MapGroup("/api").RequireAuthorization();
        var v1 = api.MapGroup("/v1");
        v1.MapGet("/orders/{orderId}", (int orderId, IOrderService orders) => orders.Get(orderId));
        v1.MapPost("/orders", (OrderDto dto) => Results.Ok(dto)).RequireAuthorization("CanCreateOrder");
        api.MapGroup("/public").MapGet("/status", () => "ok").AllowAnonymous();
    }
}
public interface IOrderService { object Get(int id); }
public sealed record OrderDto(string Name);
