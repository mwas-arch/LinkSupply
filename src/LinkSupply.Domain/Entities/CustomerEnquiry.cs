using LinkSupply.Domain.Enums;

namespace LinkSupply.Domain.Entities;

public class CustomerEnquiry
{
    public int Id { get; set; }

    public int ProductId { get; set; }
    public Product Product { get; set; } = null!;

    public string CustomerName { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
    public string? PhoneNumber { get; set; }

    public int Quantity { get; set; }
    public string? Message { get; set; }

    public CustomerEnquiryStatus Status { get; set; } =
        CustomerEnquiryStatus.New;

    public string? InternalNotes { get; set; }

    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;
    public DateTime? UpdatedAtUtc { get; set; }
}
