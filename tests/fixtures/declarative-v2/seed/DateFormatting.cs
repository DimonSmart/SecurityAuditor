public static class DateFormatting
{
    public static string Iso(DateTime value) => value.ToUniversalTime().ToString("O");
}
