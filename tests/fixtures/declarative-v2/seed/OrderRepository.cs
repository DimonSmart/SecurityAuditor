using Microsoft.Data.SqlClient;
public class OrderRepository(SqlConnection db)
{
    public object Search(string filter)
    {
        using var command = db.CreateCommand();
        command.CommandText = "SELECT Id, Owner FROM Orders WHERE Owner = '" + filter + "'";
        using var rows = command.ExecuteReader();
        return rows.Read() ? rows.GetInt32(0) : 0;
    }
    public object Read(int id)
    {
        using var command = db.CreateCommand();
        command.CommandText = "SELECT Owner FROM Orders WHERE Id = @id";
        command.Parameters.AddWithValue("@id", id);
        return command.ExecuteScalar()!;
    }
    public object ReadOwned(int id, string owner)
    {
        using var command = db.CreateCommand();
        command.CommandText = "SELECT Owner FROM Orders WHERE Id = @id AND Owner = @owner";
        command.Parameters.AddWithValue("@id", id);
        command.Parameters.AddWithValue("@owner", owner);
        return command.ExecuteScalar()!;
    }
}
