using System.ComponentModel.DataAnnotations;
using LinkSupply.Domain.Enums;
using Microsoft.AspNetCore.Mvc.Rendering;

namespace LinkSupply.Web.Models.Admin;

public class ProductAdminViewModel
{
    public int Id { get; set; }

    [Required, StringLength(80)]
    public string SKU { get; set; } = string.Empty;

    [Required, StringLength(200)]
    public string Name { get; set; } = string.Empty;

    [StringLength(2000)]
    public string? Description { get; set; }

    [Range(typeof(decimal), "0.01", "999999999")]
    public decimal Price { get; set; }

    [StringLength(1000)]
    [Url]
    [Display(Name = "Image URL")]
    public string? ImageUrl { get; set; }

    [Range(1, int.MaxValue, ErrorMessage = "Select a category.")]
    [Display(Name = "Category")]
    public int CategoryId { get; set; }

    [Display(Name = "Supplier")]
    public int? SupplierId { get; set; }

    [Display(Name = "Supplier availability")]
    public SupplierAvailabilityStatus SupplierAvailability { get; set; }
        = SupplierAvailabilityStatus.PendingConfirmation;

    [Display(Name = "Active product")]
    public bool IsActive { get; set; } = true;

    public List<SelectListItem> Categories { get; set; } = [];
    public List<SelectListItem> Suppliers { get; set; } = [];
}
