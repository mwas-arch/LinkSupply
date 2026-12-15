using LinkSupply.Domain.Enums;

namespace LinkSupply.Domain.Entities;

public class OrderItem
{
    public int Id { get; set; }

    public int OrderId { get; set; }
    public Order Order { get; set; } = null!;

    public int ProductId { get; set; }
    public Product Product { get; set; } = null!;

    // Preserve product details and price at the time of ordering.
    public string ProductName { get; set; } = string.Empty;
    public string ProductSKU { get; set; } = string.Empty;
    public decimal UnitPrice { get; set; }
    public int Quantity { get; set; }
    public decimal LineTotal { get; set; }

    public SupplierAvailabilityStatus SupplierAvailability { get; set; } =
        SupplierAvailabilityStatus.PendingConfirmation;

    public DateTime? SupplierConfirmedAtUtc { get; set; }
}
