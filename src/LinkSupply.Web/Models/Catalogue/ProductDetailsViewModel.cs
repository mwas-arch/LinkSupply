using LinkSupply.Domain.Enums;

namespace LinkSupply.Web.Models.Catalogue;

public class ProductDetailsViewModel
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string SKU { get; set; } = string.Empty;
    public string? Description { get; set; }
    public decimal Price { get; set; }
    public string? ImageUrl { get; set; }
    public string CategoryName { get; set; } = string.Empty;
    public string? SupplierName { get; set; }
    public SupplierAvailabilityStatus Availability { get; set; }

    public string AvailabilityLabel => Availability switch
    {
        SupplierAvailabilityStatus.Available => "Available",
        SupplierAvailabilityStatus.Unavailable => "Currently unavailable",
        _ => "Awaiting supplier confirmation"
    };

    public string AvailabilityClass => Availability switch
    {
        SupplierAvailabilityStatus.Available => "text-bg-success",
        SupplierAvailabilityStatus.Unavailable => "text-bg-danger",
        _ => "text-bg-warning"
    };
}
