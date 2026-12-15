public class AdminService(Microsoft.Data.SqlClient.SqlConnection db)
{
    public void Clear()
    {
        using var command = db.CreateCommand();
        command.CommandText = "DELETE FROM Orders";
        command.ExecuteNonQuery();
    }
    public void Archive()
    {
        using var command = db.CreateCommand();
        command.CommandText = "UPDATE Orders SET Archived = 1";
        command.ExecuteNonQuery();
    }
}
