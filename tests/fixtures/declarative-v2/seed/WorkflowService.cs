public class WorkflowService(WorkflowStore store)
{
    public void Approve(int id, string actor)
    {
        var item = store.GetOwned(id, actor);
        item.Status = "Approved";
        store.Save(item);
    }
    public void RequestReview(int id, string actor)
    {
        var item = store.GetOwned(id, actor);
        if (item.Status != "Draft") throw new InvalidOperationException();
        item.Status = "Pending";
        store.Save(item);
    }
}
