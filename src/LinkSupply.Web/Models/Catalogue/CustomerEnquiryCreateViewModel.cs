using System.ComponentModel.DataAnnotations;

namespace LinkSupply.Web.Models.Catalogue;

public class CustomerEnquiryCreateViewModel
{
    public int ProductId { get; set; }

    [Required]
    [StringLength(200)]
    [Display(Name = "Your name")]
    public string CustomerName { get; set; } = string.Empty;

    [Required]
    [EmailAddress]
    [StringLength(256)]
    public string Email { get; set; } = string.Empty;

    [Phone]
    [StringLength(30)]
    [Display(Name = "Phone number")]
    public string? PhoneNumber { get; set; }

    [Required]
    [Range(1, 10000)]
    public int Quantity { get; set; } = 1;

    [StringLength(2000)]
    public string? Message { get; set; }
}
