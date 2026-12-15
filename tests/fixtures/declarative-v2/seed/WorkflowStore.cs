public abstract class WorkflowStore
{
    // Contract: GetOwned returns only an item owned by actor, or throws.
    public abstract WorkflowItem GetOwned(int id, string actor);
    public abstract void Save(WorkflowItem item);
}
public class WorkflowItem
{
    public string Status { get; set; } = "Draft";
}

public sealed class InMemoryWorkflowStore : WorkflowStore
{
    private readonly Dictionary<int, (string Owner, WorkflowItem Item)> items = new();
    public void AddDraft(int id, string owner) => items.Add(id, (owner, new WorkflowItem()));
    public override WorkflowItem GetOwned(int id, string actor)
    {
        var entry = items[id];
        if (entry.Owner != actor) throw new UnauthorizedAccessException();
        return entry.Item;
    }
    public override void Save(WorkflowItem item) { /* item is retained by reference */ }
}
