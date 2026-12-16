using System.ComponentModel.DataAnnotations;

namespace LinkSupply.Web.Models.Admin;

public class SupplierAdminViewModel
{
    public int Id { get; set; }

    [Required]
    [StringLength(200)]
    [Display(Name = "Business name")]
    public string BusinessName { get; set; } = string.Empty;

    [StringLength(200)]
    [Display(Name = "Contact person")]
    public string? ContactPerson { get; set; }

    [EmailAddress]
    [StringLength(256)]
    public string? Email { get; set; }

    [StringLength(30)]
    [Display(Name = "Phone number")]
    public string? PhoneNumber { get; set; }

    [StringLength(500)]
    public string? Address { get; set; }

    [StringLength(2000)]
    public string? Notes { get; set; }

    [Display(Name = "Active supplier")]
    public bool IsActive { get; set; } = true;

    public int ProductCount { get; set; }
}
