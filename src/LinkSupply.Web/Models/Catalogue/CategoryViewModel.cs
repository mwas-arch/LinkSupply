using System.ComponentModel.DataAnnotations;

namespace LinkSupply.Web.Models.Catalogue;

public class CategoryViewModel
{
    public int Id { get; set; }

    [Required]
    [StringLength(150)]
    [Display(Name = "Category name")]
    public string Name { get; set; } = string.Empty;

    [StringLength(500)]
    public string? Description { get; set; }

    public bool IsActive { get; set; } = true;
}
