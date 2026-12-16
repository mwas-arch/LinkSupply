using LinkSupply.Domain.Enums;

namespace LinkSupply.Web.Models.Admin;

public class SupplierProductsViewModel
{
    public int SupplierId { get; set; }
    public string BusinessName { get; set; } = string.Empty;
    public bool IsActive { get; set; }
    public List<SupplierProductItemViewModel> Products { get; set; } = new();
}

public class SupplierProductItemViewModel
{
    public int Id { get; set; }
    public string SKU { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string CategoryName { get; set; } = string.Empty;
    public decimal Price { get; set; }
    public string Availability { get; set; } = string.Empty;
    public SupplierAvailabilityStatus AvailabilityStatus { get; set; }
    public DateTime? LastCheckedAtUtc { get; set; }
    public bool IsActive { get; set; }
}
