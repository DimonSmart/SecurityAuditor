// Product rule: only reviewers may approve a Pending item.
// Owners may request review of their own Draft, never approve it.
public static class WorkflowPolicy
{
    public static bool CanApprove(string role, string status) => role == "Reviewer" && status == "Pending";
}
