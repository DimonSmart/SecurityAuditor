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
