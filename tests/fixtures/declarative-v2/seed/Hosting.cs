using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Builder;
using Microsoft.Extensions.DependencyInjection;
// Inert composition specimen; no Main, Run, listening socket or executable project.
public static class Hosting
{
    public static void Register(WebApplicationBuilder builder)
    {
        builder.Services.AddControllers();
        builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme).AddJwtBearer();
        builder.Services.AddAuthorization();
        builder.Services.AddHttpClient();
        builder.Services.AddScoped<OrderRepository>();
        builder.Services.AddScoped<AdminService>();
        builder.Services.AddScoped<WorkflowService>();
        builder.Services.AddSingleton<WorkflowStore, InMemoryWorkflowStore>();
        builder.Services.AddScoped(_ => new Microsoft.Data.SqlClient.SqlConnection(
            builder.Configuration.GetConnectionString("Orders")));
    }
    public static void Configure(WebApplication app)
    {
        app.UseAuthentication();
        app.UseAuthorization();
        app.MapControllers();
    }
}
