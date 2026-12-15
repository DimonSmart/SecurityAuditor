using System.Text.Json.Serialization;

public sealed record ProfileDto(
    string DisplayName,
    [property: JsonInclude] string PasswordResetToken,
    [property: JsonInclude] string RecoveryCode);
