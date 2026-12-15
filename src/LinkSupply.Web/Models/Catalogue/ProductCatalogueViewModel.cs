using LinkSupply.Domain.Enums;

namespace LinkSupply.Web.Models.Catalogue;

public class ProductCatalogueViewModel
{
    public IReadOnlyList<ProductCardViewModel> Products { get; set; } =
        new List<ProductCardViewModel>();

    public IReadOnlyList<CategoryFilterViewModel> Categories { get; set; } =
        new List<CategoryFilterViewModel>();

    public string? SearchTerm { get; set; }
    public int? SelectedCategoryId { get; set; }
}

public class ProductCardViewModel
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string SKU { get; set; } = string.Empty;
    public decimal Price { get; set; }
    public string? ImageUrl { get; set; }
    public string CategoryName { get; set; } = string.Empty;
    public SupplierAvailabilityStatus Availability { get; set; }

    public string AvailabilityLabel => Availability switch
    {
        SupplierAvailabilityStatus.Available => "Available",
        SupplierAvailabilityStatus.Unavailable => "Currently unavailable",
        _ => "Awaiting confirmation"
    };

    public string AvailabilityClass => Availability switch
    {
        SupplierAvailabilityStatus.Available => "text-bg-success",
        SupplierAvailabilityStatus.Unavailable => "text-bg-danger",
        _ => "text-bg-warning"
    };
}

public class CategoryFilterViewModel
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
}
