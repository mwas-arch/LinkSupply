using LinkSupply.Domain.Enums;

namespace LinkSupply.Web.Models.Admin;

public class CustomerEnquiryAdminViewModel
{
    public int Id { get; set; }
    public string ProductName { get; set; } = string.Empty;
    public string ProductSKU { get; set; } = string.Empty;
    public string CustomerName { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
    public string? PhoneNumber { get; set; }
    public int Quantity { get; set; }
    public string? Message { get; set; }
    public CustomerEnquiryStatus Status { get; set; }
    public string? InternalNotes { get; set; }
    public DateTime CreatedAtUtc { get; set; }
}
